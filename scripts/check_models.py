"""Check the pinned subject-model ids against the live Models API (free; no tokens).

    python scripts/check_models.py

Writes runs/models.json (ids, display names, limits, and the capabilities we rely on).
Exits 1 if a pinned id is missing or lacks structured outputs or the effort levels used.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from stitch import llm  # noqa: E402

PINNED = {"smallest": "claude-haiku-5-5", "top": "claude-opus-5-5"}
EFFORTS = ("medium", "high")

client = llm.make_client()
live = {m.id: m for m in client.models.list()}
out, bad = {"pinned": PINNED, "all_ids": sorted(live)}, False
for role, mid in PINNED.items():
    m = live.get(mid)
    if m is None:
        print(f"MISSING {role}: {mid}")
        bad = True
        continue
    caps = m.capabilities
    caps = caps.model_dump() if hasattr(caps, "model_dump") else caps   # SDK returns a model, not a dict
    info = {"id": m.id, "display_name": m.display_name, "max_input_tokens": m.max_input_tokens,
            "max_tokens": m.max_tokens,
            "structured_outputs": caps["structured_outputs"]["supported"],
            "adaptive_thinking": caps["thinking"]["types"]["adaptive"]["supported"],
            "effort": {e: caps["effort"][e]["supported"] for e in EFFORTS}}
    out[role] = info
    ok = info["structured_outputs"] and all(info["effort"].values())
    bad |= not ok
    print(("OK  " if ok else "BAD ") + json.dumps(info))
(ROOT / "runs").mkdir(exist_ok=True)
(ROOT / "runs" / "models.json").write_text(json.dumps(out, indent=2))
sys.exit(1 if bad else 0)
