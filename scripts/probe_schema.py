"""Which answer schemas does the Anthropic API compile for a Stage 2 street case?

The Stage 2 dev check (2026-12-18) was refused with "The compiled grammar is too large"
for the Stage 1 schema scaled to 30 people x 20 steps x 12 places. This sends one tiny
request per schema variant (max_tokens 16, a one-line prompt, no Stage 2 reports), so
only grammar compilation is tested. Every call goes through the ledger.

  .venv\\Scripts\\python scripts/probe_schema.py --spend-cap 3.60 \\
      --cap-runs s2-schema-probe,s2-haiku-dev,s2-haiku,s3-haiku-dev,s3-haiku
"""
from __future__ import annotations

import argparse
import copy
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch import llm  # noqa: E402
from stitch.street import iter_items2  # noqa: E402
from stitch.tasks import answer_schema  # noqa: E402

RUN = "s2-schema-probe"


def variants(case, n_statements):
    base = answer_schema(case, n_statements)
    out = {"enum (Stage 1 schema)": base}
    v = copy.deepcopy(base)
    for n in case.names:
        v["properties"]["account"]["properties"][n]["items"] = {"type": "string"}
    out["places without enum"] = v
    v = copy.deepcopy(base)
    v["properties"]["account"] = {"type": "object", "properties": {
        n: {"type": "array", "items": {"type": "string"}} for n in case.names},
        "required": list(case.names), "additionalProperties": False}
    out["places without enum (rebuilt)"] = v
    v = copy.deepcopy(base)
    v["properties"]["culprit"] = {"type": "string"}
    for n in case.names:
        v["properties"]["account"]["properties"][n]["items"] = {"type": "string"}
    out["no enums in culprit or places"] = v
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="claude-haiku-5-5")
    ap.add_argument("--spend-cap", type=float, required=True)
    ap.add_argument("--cap-runs", required=True)
    a = ap.parse_args()
    cap_runs = set(a.cap_runs.split(","))
    if RUN not in cap_runs:
        sys.exit(f"--cap-runs must include {RUN}")
    p = ROOT / "data" / "stage2" / "dev" / "s2-dev-000000-w1.json"
    it = next(iter(iter_items2(json.loads(p.read_text()), ["plain"])))
    case, n_st = it["_case"], len(it["_statements"])
    client = llm.make_client(a.model)
    ledger = llm.Ledger(ROOT / "runs" / "calls.jsonl", group=cap_runs, group_cap=a.spend_cap)
    results = {}
    for name, schema in variants(case, n_st).items():
        try:
            r = llm.call_model(client, ledger, phase="stage2", run=RUN, item=name, model=a.model,
                               effort="low", system="Reply with JSON.", prompt="Reply with any JSON.",
                               schema=schema, max_tokens=16)
            results[name] = f"compiles (stop {r['stop_reason']}, ${r['cost_usd']:.5f})"
        except llm.BudgetExceeded as e:
            sys.exit(f"STOP budget: {e}")
        except Exception as e:  # noqa: BLE001
            results[name] = f"refused: {str(e)[:160]}"
        print(f"{name}: {results[name]}", flush=True)
    (ROOT / "runs" / RUN).mkdir(exist_ok=True)
    (ROOT / "runs" / RUN / "results.json").write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
