"""Message Batches route: the same requests as llm.call_model, at half price, asynchronously.

Spending guard, as for synchronous calls: every item's worst case (estimated input plus
max_tokens of output, at batch prices) is reserved before its batch is created and is
replaced per item by the actual cost when results arrive. When the worst case of all
remaining items would break a cap, they are sent in chunks that fit, one batch at a time.

Crash safety: a batch's id and items go to <run>/batches.jsonl the moment the batch
exists. A rerun first collects any batch whose results were not recorded, instead of
paying for the same items twice. If a process dies after booking an item but before
writing its answer, the rerun books it again: the error is an overcount, never an
undercount.
"""
from __future__ import annotations

import datetime as _dt
import json
import pathlib
import time

from . import llm


def request_params(*, model: str, effort: str, system: str, prompt: str, schema: dict | None,
                   max_tokens: int) -> dict:
    output_config = {"effort": effort}
    if schema is not None:
        output_config["format"] = {"type": "json_schema", "schema": schema}
    return {"model": model, "max_tokens": max_tokens, "system": system,
            "messages": [{"role": "user", "content": prompt}], "output_config": output_config}


def worst_case(params: dict) -> float:
    est_in = llm.estimate_tokens(params["system"] + params["messages"][0]["content"]
                                 + json.dumps(params["output_config"]))
    return llm.call_cost(params["model"], est_in, 0, 0, params["max_tokens"], batch=True)


def _error_text(res) -> str:
    err = getattr(res, "error", None)
    inner = getattr(err, "error", None)
    kind = getattr(inner, "type", None) or getattr(err, "type", None) or res.type
    msg = getattr(inner, "message", "") or ""
    return f"{res.type}: {kind} {msg}".strip()[:300]


class BatchRunner:
    def __init__(self, client, ledger: llm.Ledger, *, phase: str, run: str, model: str,
                 effort: str, max_tokens: int, state_path: pathlib.Path, poll: float = 30.0,
                 log=print):
        self.client, self.ledger = client, ledger
        self.phase, self.run_name, self.model, self.effort = phase, run, model, effort
        self.max_tokens, self.state_path, self.poll, self.log = max_tokens, state_path, poll, log

    # ---- state file -------------------------------------------------------------------
    def _records(self) -> dict:
        recs: dict = {}
        if self.state_path.exists():
            for line in self.state_path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    r = json.loads(line)
                    recs.setdefault(r["batch_id"], {}).update(r)
        return recs

    def _append(self, rec: dict):
        rec = {"ts": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"), **rec}
        with self.state_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
            f.flush()

    def open_items(self) -> set:
        """Items in batches whose results have not been recorded yet."""
        return {i for r in self._records().values() if not r.get("done") for i in r["items"]}

    # ---- main loop ----------------------------------------------------------------------
    def run(self, requests: dict, done: set):
        """requests: item_id -> params (new items only). done: items already answered.
        Yields (item_id, result | None, error | None). Raises llm.BudgetExceeded when not
        even one more item fits under a cap."""
        done = set(done)
        for bid, rec in self._records().items():
            if rec.get("done"):
                continue
            worst = {i: w for i, w in rec["worst"].items() if i not in done}
            for w in worst.values():
                self.ledger.reserve(self.phase, w, force=True)   # already committed
            self.log(f"resuming batch {bid} ({len(worst)} items to collect)")
            for iid, res, err in self._collect(bid, worst):
                if res is not None:
                    done.add(iid)
                yield iid, res, err

        todo = [(i, p) for i, p in requests.items() if i not in done]
        while todo:
            head = self.ledger.headroom(self.phase) * 0.98
            chunk, total = [], 0.0
            for i, p in todo:
                w = worst_case(p)
                if total + w > head:
                    break
                chunk.append((i, p, w))
                total += w
            if not chunk:
                raise llm.BudgetExceeded(
                    f"no room for another item: headroom ${head:.4f}, next item up to "
                    f"${worst_case(todo[0][1]):.4f}")
            for _, _, w in chunk:
                self.ledger.reserve(self.phase, w)
            try:
                b = self.client.messages.batches.create(
                    requests=[{"custom_id": i, "params": p} for i, p, _ in chunk])
            except Exception:
                for _, _, w in chunk:      # nothing was created, so nothing can be billed
                    self.ledger.release(self.phase, w)
                raise
            worst = {i: w for i, _, w in chunk}
            self._append({"batch_id": b.id, "model": self.model, "items": list(worst),
                          "worst": worst, "reserved_usd": round(total, 6)})
            self.log(f"created batch {b.id}: {len(chunk)} items, worst case ${total:.2f} reserved "
                     f"({len(todo) - len(chunk)} items left for later batches)")
            yield from self._collect(b.id, worst)
            todo = todo[len(chunk):]

    def _collect(self, bid: str, worst: dict):
        t0, last = time.time(), None
        while True:
            b = self.client.messages.batches.retrieve(bid)
            if b.processing_status == "ended":
                break
            c = b.request_counts
            status = (c.processing, c.succeeded, c.errored)
            if status != last:
                self.log(f"  batch {bid}: {c.processing} processing, {c.succeeded} succeeded, "
                         f"{c.errored} errored ({time.time() - t0:.0f}s)")
                last = status
            time.sleep(self.poll)
        seen = set()
        for res in self.client.messages.batches.results(bid):
            iid = res.custom_id
            if iid not in worst or iid in seen:
                continue
            seen.add(iid)
            row = {"run": self.run_name, "item": iid, "model": self.model, "effort": self.effort,
                   "mode": "batch", "batch_id": bid, "max_tokens": self.max_tokens}
            r = res.result
            if r.type != "succeeded":          # errored, canceled, expired: not billed
                row.update(cost_usd=0.0, error=_error_text(r))
                self.ledger.settle(self.phase, worst[iid], row)
                yield iid, None, row["error"]
                continue
            msg = r.message
            i, cw, cr, o = llm._usage(msg)
            cost = llm.call_cost(self.model, i, cw, cr, o, batch=True)
            text = "".join(bl.text for bl in msg.content if getattr(bl, "type", "") == "text")
            row.update(model_served=getattr(msg, "model", None), request_id=getattr(msg, "id", None),
                       input_tokens=i, cache_write_tokens=cw, cache_read_tokens=cr,
                       output_tokens=o, cost_usd=cost, stop_reason=msg.stop_reason)
            self.ledger.settle(self.phase, worst[iid], row)
            yield iid, {"text": text, "stop_reason": msg.stop_reason, "cost_usd": cost,
                        "input_tokens": i, "cache_write_tokens": cw, "cache_read_tokens": cr,
                        "output_tokens": o, "model_served": row["model_served"],
                        "request_id": row["request_id"], "seconds": None}, None
        for iid in worst.keys() - seen:        # should not happen; book the worst case
            row = {"run": self.run_name, "item": iid, "model": self.model, "effort": self.effort,
                   "mode": "batch", "batch_id": bid, "max_tokens": self.max_tokens,
                   "cost_usd": worst[iid], "cost_is_worst_case": True,
                   "error": "missing from batch results"}
            self.ledger.settle(self.phase, worst[iid], row)
            yield iid, None, row["error"]
        self._append({"batch_id": bid, "done": True})
