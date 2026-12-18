"""Put Stage 1 items to a subject model (arm: alone) and score every answer.

    python scripts/run_models.py --run pilot-haiku --phase pilot --model claude-haiku-5-5 \
        --split dev --seeds 0-9

Writes runs/<run>/config.json, answers.jsonl and scores.jsonl; every call also goes to
the cost ledger runs/calls.jsonl. Resumable: items already answered are skipped.
--batch sends the items through the Message Batches API (half price, asynchronous,
Claude models only); batch ids go to runs/<run>/batches.jsonl so a rerun collects a
batch instead of paying for it twice.
--dry-run uses a fake client that replies with the translator ceiling's answer: no
network, no key, no spend (its ledger is runs/dryrun/calls.jsonl).
"""
import argparse
import concurrent.futures as cf
import json
import pathlib
import subprocess
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch import agent  # noqa: E402
from stitch import batch as batchmod  # noqa: E402
from stitch import llm  # noqa: E402
from stitch.items import iter_items  # noqa: E402
from stitch.liars import answer_schema3, ceiling_answer3, iter_items3, score_liars  # noqa: E402
from stitch.street import iter_items2  # noqa: E402
from stitch.score import extract_json, score_answer  # noqa: E402
from stitch import solver_tool3  # noqa: E402
from stitch.solver_tool import TOOL_VERSION, translation_diff  # noqa: E402
from stitch.tasks import PROMPT_VERSION, SYSTEM_PROMPT, answer_schema  # noqa: E402


def seed_list(spec: str) -> list[int]:
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return out


def git_commit() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:  # noqa: BLE001
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--phase", required=True, choices=llm.PHASES)
    ap.add_argument("--model", required=True, choices=sorted(llm.PRICES))
    ap.add_argument("--stage", type=int, default=1, choices=[1, 2, 3])
    ap.add_argument("--arm", default="alone", choices=["alone", "solver"])
    ap.add_argument("--effort", default="medium", choices=["low", "medium", "high", "xhigh", "max"])
    ap.add_argument("--split", required=True, choices=["dev", "test"])
    ap.add_argument("--seeds", required=True, help="world indices, e.g. 0-9 or 0,3,5")
    ap.add_argument("--widths", default="1,2,3")
    ap.add_argument("--styles", default="plain,formal")
    ap.add_argument("--offsets", default=None, help="subset of ladder offsets, e.g. -3,0,3")
    ap.add_argument("--sizes", default=None, help="Stage 2: subset of sizes, e.g. 100,300")
    ap.add_argument("--liars", default="0,1,2", help="Stage 3: liar counts")
    ap.add_argument("--max-tokens", type=int, default=32000)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--batch", action="store_true", help="use the Message Batches API")
    ap.add_argument("--poll", type=float, default=30.0, help="seconds between batch status checks")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--spend-cap", type=float, default=None,
                    help="hard cap in USD on everything ever booked by the runs in --cap-runs")
    ap.add_argument("--cap-runs", default=None,
                    help="comma-separated runs the --spend-cap covers (default: this run only)")
    ap.add_argument("--tool", choices=["solver2", "solver3"], default="solver2",
                    help="solve-tool format for --arm solver (solver3: compact numbered lines)")
    ap.add_argument("--gemini-free-tier", action="store_true",
                    help="the Gemini key's Google project has no billing account: book calls at $0 "
                         "and keep the paid-tier price in paid_equiv_usd")
    a = ap.parse_args()
    if a.batch and a.model.startswith("gemini"):
        sys.exit("--batch is for Claude models only")
    if a.batch and a.arm == "solver":
        sys.exit("--batch is for the alone arm only")

    if a.tool != "solver2" and a.arm != "solver":
        sys.exit("--tool is for --arm solver only")
    if a.gemini_free_tier and not a.model.startswith("gemini"):
        sys.exit("--gemini-free-tier is for Gemini models only")
    llm.GEMINI_FREE_TIER = a.gemini_free_tier
    base = ROOT / "runs" / ("dryrun" if a.dry_run else "")
    out = base / a.run
    out.mkdir(parents=True, exist_ok=True)
    config = {"run": a.run, "phase": a.phase, "stage": a.stage, "arm": a.arm, "model": a.model,
              "effort": a.effort, "split": a.split, "seeds": a.seeds, "widths": a.widths,
              "styles": a.styles, "offsets": a.offsets, "max_tokens": a.max_tokens,
              "prompt_version": PROMPT_VERSION, "structured_output": a.stage != 2,
              "mode": "batch" if a.batch else "sync", "dry_run": a.dry_run,
              "gemini_free_tier": a.gemini_free_tier}
    if a.stage == 2:
        config["sizes"] = a.sizes
    if a.stage == 3:
        config["liars"] = a.liars
    if a.arm == "solver":
        config["tool_version"] = TOOL_VERSION if a.tool == "solver2" else solver_tool3.TOOL_VERSION
    cfg_path = out / "config.json"
    if cfg_path.exists():
        old = json.loads(cfg_path.read_text())
        dflt = {"mode": "sync", "stage": 1, "gemini_free_tier": False}   # keys added after the first runs
        diff = {k: (old.get(k, dflt.get(k)), v) for k, v in config.items()
                if old.get(k, dflt.get(k)) != v}
        if diff:
            sys.exit(f"{cfg_path} exists with a different config: {diff}")
    else:
        import anthropic
        cfg_path.write_text(json.dumps({**config, "sdk": anthropic.__version__,
                                        "git_commit": git_commit()}, indent=2))

    done = set()
    ans_path, sc_path = out / "answers.jsonl", out / "scores.jsonl"
    if ans_path.exists():
        done = {json.loads(line)["item_id"] for line in ans_path.read_text().splitlines() if line}

    widths = {int(w) for w in a.widths.split(",")}
    styles = tuple(a.styles.split(","))
    offsets = {int(o) for o in a.offsets.split(",")} if a.offsets else None
    sizes = {int(s) for s in a.sizes.split(",")} if a.sizes else None
    files = []
    for seed in seed_list(a.seeds):
        for w in sorted(widths):
            if a.stage == 3:
                files += [(f"s3-{a.split}-{seed:06d}-w{w}-L{n}.json", n) for n in a.liars.split(",")]
            else:
                files.append((f"s{a.stage}-{a.split}-{seed:06d}-w{w}.json", None))
    items_of = {1: iter_items, 2: iter_items2, 3: iter_items3}[a.stage]
    items, all_items = [], []
    for name, _ in files:
        p = ROOT / "data" / f"stage{a.stage}" / a.split / name
        if not p.exists():
            sys.exit(f"missing {p}: build it with scripts/build_stage{a.stage}.py")
        for it in items_of(json.loads(p.read_text()), styles):
            if offsets is not None and it["offset"] not in offsets:
                continue
            if sizes is not None and it.get("size") not in sizes:
                continue
            all_items.append(it)
            if it["item_id"] not in done:
                items.append(it)
    if a.limit:
        items = items[:a.limit]
    print(f"{len(items)} items to run ({len(done)} already done)")

    if a.dry_run:
        from stitch.ceiling import ceiling_answer
        ceil = ceiling_answer3 if a.stage == 3 else ceiling_answer
        client = llm.FakeClient(lambda prompt: json.dumps(ceil(prompt)))
    else:
        client = llm.make_client(a.model)
    cap_runs = set(a.cap_runs.split(",")) if a.cap_runs else {a.run}
    if a.spend_cap is not None and a.run not in cap_runs:
        sys.exit(f"--cap-runs must include this run ({a.run})")
    ledger = llm.Ledger(base / "calls.jsonl", group=cap_runs if a.spend_cap is not None else None,
                        group_cap=a.spend_cap)
    if a.spend_cap is not None:
        print(f"spending cap ${a.spend_cap:.2f} on runs {sorted(cap_runs)}: "
              f"${ledger.group_spent():.4f} already booked", flush=True)
    print(f"spent so far: pilot ${ledger.spent()['pilot']:.4f}, project ${ledger.spent()['project']:.4f}")

    stop = threading.Event()
    n_ok = n_err = 0

    def record(fa, fs, it, r):
        nonlocal n_ok
        parsed = extract_json(r["text"])
        sc = score_answer(it["_case"], it["k"], it["snap"], it["_culprit"], it["_statements"],
                          it["_cons"], parsed)
        meta = {k: it[k] for k in ("item_id", "case_id", "width", "k", "offset", "snap",
                                   "style", "log2_accounts", "n_culprits", "size", "n_liars")
                if k in it}
        if a.stage == 3:
            sc = {**score_liars(parsed, it["_liars"], it["_witnesses"], it["_reports3"],
                                it["_case"]), **sc}
        tool = {}
        if a.arm == "solver":
            calls = r.get("tool_calls", [])
            good = [c for c in calls if not c["is_error"]]
            tool = {"arm": "solver", "turns": r.get("turns"), "n_tool_calls": len(calls),
                    "n_tool_errors": len(calls) - len(good)}
            if good:
                # the fullest translation (most constraints; the latest on ties) is the one
                # compared with the parser's; later calls are often short follow-up checks
                key = "lines" if a.tool == "solver3" else "constraints"
                main = max(enumerate(good), key=lambda e: (len(e[1]["input"].get(key) or []), e[0]))[1]
                diff = solver_tool3.translation_diff3 if a.tool == "solver3" else translation_diff
                d = diff(it["_case"], main["input"], it["_cons"])
                tool.update({f"translation_{k}": v for k, v in d.items()})
                tool["translation_exact"] = d.get("missing") == 0 and d.get("extra") == 0
        fa.write(json.dumps({**meta, "model": a.model, "effort": a.effort, **{
            k: r[k] for k in ("stop_reason", "cost_usd", "input_tokens", "output_tokens",
                              "cache_read_tokens", "model_served", "request_id", "seconds")},
            **({"turns": r.get("turns"), "tool_calls": r.get("tool_calls")} if tool else {}),
            "text": r["text"]}) + "\n")
        fs.write(json.dumps({**meta, "run": a.run, "model": a.model, "effort": a.effort,
                             "stop_reason": r["stop_reason"], "cost_usd": r["cost_usd"],
                             "input_tokens": r["input_tokens"], "output_tokens": r["output_tokens"],
                             **tool, **sc}) + "\n")
        fa.flush()
        fs.flush()
        n_ok += 1
        if n_ok % 20 == 0:
            s = ledger.spent()
            print(f"  {n_ok} done; pilot ${s['pilot']:.4f}, project ${s['project']:.4f}", flush=True)

    def schema_for(it):
        # Stage 2 goes without a schema: Anthropic refuses the 30-person account schema
        # ("compiled grammar is too large", scripts/probe_schema.py, 2026-12-18). The prompt
        # already gives the exact JSON shape, and score_answer validates every name and place.
        if a.stage == 2:
            return None
        if a.stage == 3:
            return answer_schema3(it["_case"], it["_witnesses"], len(it["_statements"]))
        return answer_schema(it["_case"], len(it["_statements"]))

    def work(it):
        if stop.is_set():
            return it, None, "skipped"
        try:
            if a.arm == "solver":
                r = agent.solve_with_tool(client, ledger, phase=a.phase, run=a.run,
                                          item=it["item_id"], model=a.model, effort=a.effort,
                                          case=it["_case"], system=SYSTEM_PROMPT,
                                          prompt=it["prompt"], schema=schema_for(it),
                                          max_tokens=a.max_tokens, n_reports=it["k"], tool=a.tool)
            else:
                r = llm.call_model(client, ledger, phase=a.phase, run=a.run, item=it["item_id"],
                                   model=a.model, effort=a.effort, system=SYSTEM_PROMPT,
                                   prompt=it["prompt"], schema=schema_for(it),
                                   max_tokens=a.max_tokens)
            return it, r, None
        except llm.BudgetExceeded as e:
            stop.set()
            return it, None, f"budget: {e}"
        except Exception as e:  # noqa: BLE001
            if type(e).__name__ == "QuotaExhausted":
                stop.set()
                return it, None, f"quota: {e}"
            return it, None, f"{type(e).__name__}: {str(e)[:300]}"

    with ans_path.open("a", encoding="utf-8") as fa, sc_path.open("a", encoding="utf-8") as fs:
        if a.batch:
            by_id = {it["item_id"]: it for it in all_items}
            runner = batchmod.BatchRunner(client, ledger, phase=a.phase, run=a.run, model=a.model,
                                          effort=a.effort, max_tokens=a.max_tokens,
                                          state_path=out / "batches.jsonl", poll=a.poll,
                                          log=lambda m: print(m, flush=True))
            reqs = {it["item_id"]: batchmod.request_params(
                        model=a.model, effort=a.effort, system=SYSTEM_PROMPT, prompt=it["prompt"],
                        schema=schema_for(it), max_tokens=a.max_tokens)
                    for it in items}
            try:
                for iid, r, err in runner.run(reqs, done):
                    if err:
                        n_err += 1
                        print("ERROR", iid, err, flush=True)
                    else:
                        record(fa, fs, by_id[iid], r)
            except llm.BudgetExceeded as e:
                stop.set()
                print(f"STOP budget: {e}", flush=True)
        else:
            with cf.ThreadPoolExecutor(max_workers=a.workers) as ex:
                for it, r, err in ex.map(work, items):
                    if err:
                        if err != "skipped":
                            n_err += 1
                            print("ERROR", it["item_id"], err, flush=True)
                        continue
                    record(fa, fs, it, r)
    s = ledger.spent()
    print(f"finished: {n_ok} answered, {n_err} errors{', STOPPED (budget cap or daily quota; rerun to resume)' if stop.is_set() else ''}; "
          f"spent pilot ${s['pilot']:.4f}, project ${s['project']:.4f}")
    sys.exit(2 if stop.is_set() else 0)


if __name__ == "__main__":
    main()
