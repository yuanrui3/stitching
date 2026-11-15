"""Turn a case file into prompt items (one per ladder point and rendering style)."""
from __future__ import annotations

from .build import load_case
from .fragments import compile_all
from .tasks import build_prompt


def iter_items(case_json: dict, styles=("plain", "formal")):
    world, frags = load_case(case_json)
    case = world.case
    for p in case_json["points"]:
        k = p["k"]
        statements = [((s, r, t), c) for s, r, t, c in p["statements"]]
        cons = compile_all(case, frags[:k])
        for style in styles:
            yield {
                "item_id": f"{case_json['id']}-k{k:03d}-{style}",
                "case_id": case_json["id"], "width": case_json["width"], "k": k,
                "offset": p["offset"], "snap": case_json["snap"], "style": style,
                "log2_accounts": p["log2_accounts"], "n_culprits": len(p["culprits"]),
                "prompt": build_prompt(case, frags[:k], statements, style),
                # for scoring, not shown to the reader:
                "_case": case, "_culprit": case_json["culprit"], "_statements": statements,
                "_cons": cons,
            }
