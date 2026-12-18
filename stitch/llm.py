"""Calls to subject models, with a per-call cost ledger and hard spending caps.

Every Messages call is appended to the ledger (runs/calls.jsonl): tokens, cost,
request id, stop reason. The API key is never logged or written anywhere.

Spending guard. Before a call, its worst case (estimated input plus max_tokens of
output, at full price) is reserved against both caps; after it, the actual cost
replaces the reservation. A call that could break a cap is refused with
BudgetExceeded, so the caps hold even with calls in flight. If a call dies in a way
that may have been billed, the worst case is booked as its cost.

Caps (from the brief): $10 for the pilot (rows with phase "pilot"), $100 for the
whole project (all rows). Only one process may hold the ledger at a time.
"""
from __future__ import annotations

import atexit
import datetime as _dt
import json
import os
import pathlib
import sys
import threading
import time
from types import SimpleNamespace

API_BASE_URL = "https://api.anthropic.com"   # pinned, so no proxy or env override is used

# USD per million tokens. Source: the claude-api skill's model table, read 2026-11-14.
# Cache prices follow the standard multipliers (write 1.25x input, read 0.1x) where the
# table gives none. Haiku 5.5 costs more on prompts over 100K tokens; ours are ~3K.
PRICES = {
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_write": 0.125, "cache_read": 0.01,
                         "long_prompt": 100_000, "long_input": 0.50, "long_output": 2.50},
    "claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
    "claude-fable-5-2": {"input": 8.00, "output": 40.00, "cache_write": 10.00, "cache_read": 0.20},
    # Google paid-tier prices (output includes thinking), from aistudio.google.com/docs/pricing,
    # read 2026-11-15. On the free tier the actual charge is $0; the ledger books these
    # paid-equivalent prices anyway, so the caps hold even if the key's project is billed.
    "gemini-3.5-flash-lite": {"input": 0.30, "output": 2.50, "cache_write": 0.30, "cache_read": 0.03},
    "gemini-3.8-flash": {"input": 0.75, "output": 3.75, "cache_write": 0.75, "cache_read": 0.075},
}
BATCH_DISCOUNT = 0.5
# Gemini billing. False (default): calls are booked at paid-tier prices. True: the key belongs to
# a Google project with no billing account (free tier), so calls are booked at their actual $0,
# with the paid-tier price kept in "paid_equiv_usd" (owner's Gate 2 decision, 2026-12-18).
# Set per run by run_models.py --gemini-free-tier.
GEMINI_FREE_TIER = False
CAPS = {"pilot": 10.0, "project": 100.0}
PHASES = ("pilot", "stage1", "stage2", "stage3")


class BudgetExceeded(RuntimeError):
    pass


def call_cost(model: str, input_tokens: int, cache_write: int, cache_read: int,
              output_tokens: int, batch: bool = False) -> float:
    p = PRICES[model]
    pin, pout = p["input"], p["output"]
    if "long_prompt" in p and input_tokens + cache_write + cache_read > p["long_prompt"]:
        pin, pout = p["long_input"], p["long_output"]
    usd = (input_tokens * pin + cache_write * p["cache_write"] + cache_read * p["cache_read"]
           + output_tokens * pout) / 1e6
    return usd * (BATCH_DISCOUNT if batch else 1.0)


def estimate_tokens(text: str) -> int:
    """Deliberately generous (3 characters per token); used only for reservations."""
    return len(text) // 3 + 50


class Ledger:
    """Append-only JSONL ledger with cap enforcement. Thread-safe within one process."""

    def __init__(self, path: str | os.PathLike, caps: dict = CAPS, group: set | None = None,
                 group_cap: float | None = None):
        """group / group_cap: an extra hard cap on everything ever booked by the runs named in
        `group` (all rows with that "run"), plus what this process has in flight. Every
        reservation made through this ledger counts toward it, so the process must be one of
        those runs. Used to hold a spending round to an owner-set limit."""
        self.path = pathlib.Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.caps = dict(caps)
        self._lock = threading.Lock()
        self._pending = {"pilot": 0.0, "project": 0.0}
        self._spent = {"pilot": 0.0, "project": 0.0}
        self.group = set(group or ())
        self.group_cap = group_cap
        self._gspent = 0.0
        self._gpending = 0.0
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    row = json.loads(line)
                    self._add(row["phase"], row["cost_usd"], self._spent)
                    if row.get("run") in self.group:
                        self._gspent += row["cost_usd"]
        self._lockfile = self.path.with_suffix(".lock")
        try:
            fd = os.open(self._lockfile, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
        except FileExistsError:
            raise RuntimeError(f"{self._lockfile} exists: another run holds the ledger "
                               "(delete it only if no run is active)") from None
        atexit.register(self.close)

    @staticmethod
    def _add(phase: str, usd: float, acc: dict):
        acc["project"] += usd
        if phase == "pilot":
            acc["pilot"] += usd

    def spent(self) -> dict:
        with self._lock:
            return dict(self._spent)

    def group_spent(self) -> float:
        with self._lock:
            return self._gspent

    def reserve(self, phase: str, usd: float, force: bool = False) -> float:
        """Reserve a call's worst case. force=True skips the cap check: only for money that
        is already committed (a batch created by an earlier process whose results are
        still to be booked)."""
        if phase not in PHASES:
            raise ValueError(f"unknown phase {phase!r}")
        with self._lock:
            for cap in ("pilot", "project"):
                if force or (cap == "pilot" and phase != "pilot"):
                    continue
                if self._spent[cap] + self._pending[cap] + usd > self.caps[cap]:
                    raise BudgetExceeded(
                        f"{cap} cap ${self.caps[cap]:.2f}: spent ${self._spent[cap]:.4f}, "
                        f"in flight ${self._pending[cap]:.4f}, next call up to ${usd:.4f}")
            if (not force and self.group_cap is not None
                    and self._gspent + self._gpending + usd > self.group_cap):
                raise BudgetExceeded(
                    f"spending cap ${self.group_cap:.2f} for runs {sorted(self.group)}: spent "
                    f"${self._gspent:.4f}, in flight ${self._gpending:.4f}, next call up to ${usd:.4f}")
            self._add(phase, usd, self._pending)
            self._gpending += usd
            return usd

    def release(self, phase: str, usd: float):
        """Drop a reservation for a request that was never sent."""
        with self._lock:
            self._add(phase, -usd, self._pending)
            self._gpending -= usd

    def headroom(self, phase: str) -> float:
        """How much more may be reserved for this phase before a cap is hit."""
        with self._lock:
            caps = ("pilot", "project") if phase == "pilot" else ("project",)
            room = min(self.caps[c] - self._spent[c] - self._pending[c] for c in caps)
            if self.group_cap is not None:
                room = min(room, self.group_cap - self._gspent - self._gpending)
            return room

    def settle(self, phase: str, reserved: float, row: dict):
        row = {"ts": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
               "phase": phase, **row}
        with self._lock:
            self._add(phase, -reserved, self._pending)
            self._add(phase, row["cost_usd"], self._spent)
            self._gpending -= reserved
            if row.get("run") in self.group:
                self._gspent += row["cost_usd"]
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, sort_keys=True) + "\n")
                f.flush()
                os.fsync(f.fileno())

    def close(self):
        try:
            self._lockfile.unlink()
        except FileNotFoundError:
            pass


def api_key() -> str:
    """ANTHROPIC_API_KEY from the process environment, or (Windows) the user-level
    environment that `setx` writes, so a key set after the app started is still seen.
    Never printed, logged or stored."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                key, _ = winreg.QueryValueEx(h, "ANTHROPIC_API_KEY")
        except OSError:
            key = None
    if not key:
        raise SystemExit("ANTHROPIC_API_KEY is not set in the environment.")
    return key


class GeminiClient:
    """Marker for the Gemini route; calls go through stitch.gemini (plain HTTPS)."""

    def __init__(self):
        from . import gemini
        gemini.gemini_key()   # fail early if the key is missing


def make_client(model: str = "claude"):
    if model.startswith("gemini"):
        return GeminiClient()
    import anthropic
    return anthropic.Anthropic(api_key=api_key(), base_url=API_BASE_URL, max_retries=4,
                               timeout=900.0)


def _call_gemini(ledger, phase, reserved, row, *, model, effort, system, prompt, schema,
                 max_tokens, messages=None, tools=None) -> dict:
    from . import gemini
    events: list = []
    t0 = time.time()
    try:
        resp = gemini.generate(model, system, prompt, schema, max_tokens,
                               thinking={"thinkingLevel": effort}, events=events,
                               contents=messages, tools=tools)
    except Exception as e:  # noqa: BLE001 - every failure must be booked
        billed = not isinstance(e, (gemini.GeminiError, gemini.QuotaExhausted))
        row.update(cost_usd=reserved if billed else 0.0, cost_is_worst_case=billed,
                   error=f"{type(e).__name__}: {str(e)[:300]}", waits=events,
                   seconds=round(time.time() - t0, 2))
        ledger.settle(phase, reserved, row)
        raise
    i, cached, vis, thought = gemini.response_usage(resp)
    o = vis + thought
    paid = call_cost(model, i - cached, 0, cached, o)
    cost = 0.0 if GEMINI_FREE_TIER else paid
    row.update(model_served=resp.get("modelVersion"), request_id=resp.get("responseId"),
               input_tokens=i, cache_write_tokens=0, cache_read_tokens=cached,
               output_tokens=o, thinking_tokens=thought, cost_usd=cost, paid_equiv_usd=paid,
               cost_basis="free tier: actual $0" if GEMINI_FREE_TIER else "paid-tier equivalent",
               stop_reason=gemini.finish_reason(resp),
               waits=events, seconds=round(time.time() - t0, 2))
    ledger.settle(phase, reserved, row)
    return {"text": gemini.response_text(resp), "stop_reason": row["stop_reason"],
            "cost_usd": cost, "input_tokens": i, "cache_write_tokens": 0,
            "cache_read_tokens": cached, "output_tokens": o, "model_served": row["model_served"],
            "request_id": row["request_id"], "seconds": row["seconds"],
            "content": gemini.response_content(resp), "tool_calls": gemini.function_calls(resp)}


def _usage(msg) -> tuple[int, int, int, int]:
    u = msg.usage
    return (u.input_tokens or 0, getattr(u, "cache_creation_input_tokens", 0) or 0,
            getattr(u, "cache_read_input_tokens", 0) or 0, u.output_tokens or 0)


def _jsonable(o):
    return o.model_dump() if hasattr(o, "model_dump") else str(o)


def call_model(client, ledger: Ledger, *, phase: str, run: str, item: str, model: str,
               effort: str, system: str, prompt: str, schema: dict | None,
               max_tokens: int, messages: list | None = None, tools: list | None = None,
               turn: int | None = None) -> dict:
    """One streamed Messages call (or Gemini generateContent call). Returns {"text",
    "stop_reason", "cost_usd", ..., "content", "tool_calls"}. `messages` (provider format)
    replaces the single user turn built from `prompt`, for multi-turn tool use.
    Raises BudgetExceeded before the call if a cap could be broken."""
    est_text = system + prompt + (json.dumps(schema) if schema else "")
    if messages:
        est_text += json.dumps(messages[1:], default=_jsonable) + json.dumps(tools or [])
    est_in = estimate_tokens(est_text)
    free = GEMINI_FREE_TIER and isinstance(client, GeminiClient)
    reserved = ledger.reserve(phase, 0.0 if free else call_cost(model, est_in, 0, 0, max_tokens))
    if isinstance(client, GeminiClient):
        row = {"run": run, "item": item, "model": model, "effort": effort, "mode": "sync",
               "max_tokens": max_tokens, "provider": "google"}
        if turn is not None:
            row["turn"] = turn
        return _call_gemini(ledger, phase, reserved, row, model=model, effort=effort,
                            system=system, prompt=prompt, schema=schema, max_tokens=max_tokens,
                            messages=messages, tools=tools)
    output_config = {"effort": effort}
    if schema is not None:
        output_config["format"] = {"type": "json_schema", "schema": schema}
    t0 = time.time()
    row = {"run": run, "item": item, "model": model, "effort": effort, "mode": "sync",
           "max_tokens": max_tokens}
    if turn is not None:
        row["turn"] = turn
    extra = {"tools": tools} if tools else {}
    try:
        with client.messages.stream(model=model, max_tokens=max_tokens, system=system,
                                    messages=messages or [{"role": "user", "content": prompt}],
                                    output_config=output_config, **extra) as stream:
            msg = stream.get_final_message()
    except Exception as e:  # noqa: BLE001 - every failure must be booked
        import anthropic
        billed = not isinstance(e, (anthropic.APIStatusError, BudgetExceeded))
        row.update(cost_usd=reserved if billed else 0.0, cost_is_worst_case=billed,
                   error=f"{type(e).__name__}: {str(e)[:300]}", seconds=round(time.time() - t0, 2))
        ledger.settle(phase, reserved, row)
        raise
    i, cw, cr, o = _usage(msg)
    cost = call_cost(model, i, cw, cr, o)
    text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    row.update(model_served=getattr(msg, "model", None),
               request_id=getattr(msg, "_request_id", None), input_tokens=i,
               cache_write_tokens=cw, cache_read_tokens=cr, output_tokens=o, cost_usd=cost,
               stop_reason=msg.stop_reason, seconds=round(time.time() - t0, 2))
    ledger.settle(phase, reserved, row)
    calls = [{"id": b.id, "name": b.name, "input": b.input}
             for b in msg.content if getattr(b, "type", "") == "tool_use"]
    return {"text": text, "stop_reason": msg.stop_reason, "cost_usd": cost, "input_tokens": i,
            "cache_write_tokens": cw, "cache_read_tokens": cr, "output_tokens": o,
            "model_served": row["model_served"], "request_id": row["request_id"],
            "seconds": row["seconds"], "content": msg.content, "tool_calls": calls}


class FakeClient:
    """Stands in for anthropic.Anthropic in dry runs and tests: no network, no key.
    `responder(prompt) -> str` supplies the reply text; usage is invented but plausible."""

    def __init__(self, responder):
        self.messages = SimpleNamespace(stream=self._stream, batches=_FakeBatches(self))
        self._responder = responder

    def _message(self, model, prompt):
        text = self._responder(prompt)
        return SimpleNamespace(
            id="msg_fake", content=[SimpleNamespace(type="text", text=text)],
            stop_reason="end_turn", model=model, _request_id="fake",
            usage=SimpleNamespace(input_tokens=len(prompt) // 4, output_tokens=len(text) // 4 + 2000,
                                  cache_creation_input_tokens=0, cache_read_input_tokens=0))

    def _stream(self, *, model, max_tokens, system, messages, output_config, tools=None):
        msg = self._message(model, messages[0]["content"])

        class _Ctx:
            def __enter__(self_inner):
                return SimpleNamespace(get_final_message=lambda: msg)

            def __exit__(self_inner, *a):
                return False
        return _Ctx()


class _FakeBatches:
    """messages.batches for FakeClient: a batch ends at once. Prompts containing
    FAKE_ERROR come back as errored results."""

    def __init__(self, owner):
        self._owner, self._store, self.created = owner, {}, []

    def create(self, *, requests):
        bid = f"msgbatch_fake{len(self._store)}"
        out = []
        for r in requests:
            p = r["params"]
            prompt = p["messages"][0]["content"]
            if "FAKE_ERROR" in prompt:
                res = SimpleNamespace(type="errored", error=SimpleNamespace(
                    type="error", error=SimpleNamespace(type="overloaded_error")))
            else:
                res = SimpleNamespace(type="succeeded",
                                      message=self._owner._message(p["model"], prompt))
            out.append(SimpleNamespace(custom_id=r["custom_id"], result=res))
        self._store[bid] = out
        self.created.append(bid)
        return self.retrieve(bid)

    def retrieve(self, bid):
        n = len(self._store[bid])
        return SimpleNamespace(id=bid, processing_status="ended",
                               request_counts=SimpleNamespace(processing=0, succeeded=n, errored=0))

    def results(self, bid):
        return iter(self._store[bid])
