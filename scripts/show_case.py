"""Write a human-readable case file with the solver's answers.

    python scripts/show_case.py data/stage1/dev/s1-dev-000004-w2.json > docs/casefiles/x.md
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.build import load_case  # noqa: E402
from stitch.ceiling import ceiling_answer  # noqa: E402
from stitch.fragments import fragment_width  # noqa: E402
from stitch.render import render_fragment, render_header, render_statement  # noqa: E402
from stitch.tasks import LABELS, build_prompt  # noqa: E402

cj = json.loads(pathlib.Path(sys.argv[1]).read_text())
world, frags = load_case(cj)
c = world.case
snap = cj["snap"]
last = max(p["k"] for p in cj["points"])
out = [f"# Case {cj['id']}  (erasure width {cj['width']})", ""]
out += ["## What the reader is told", "", "```", render_header(c), "```", ""]
out += [f"## Reports 1-{last} (plain rendering; formal rendering in brackets)", "",
        "Snap point k* = **%d**: after report %d exactly one suspect can be the culprit." % (snap, snap), ""]
for i, f in enumerate(frags[:last], 1):
    mark = " **<- snap**" if i == snap else ""
    rep = " *(repeat report)*" if i > cj["n_pool"] else ""
    out.append(f"{i}. {render_fragment(c, f, 'plain')}  [`{render_fragment(c, f, 'formal')}`]"
               f" (fits {fragment_width(c, f)}){mark}{rep}")
out += ["", "## Solver ground truth at the ladder points", "",
        "| k | offset | possible culprits | accounts | log2 accounts |", "|---|---|---|---|---|"]
for p in cj["points"]:
    names = ", ".join(c.names[s] for s in p["culprits"])
    out.append(f"| {p['k']} | {p['offset']:+d} | {names} | {p['n_accounts']:,} | {p['log2_accounts']:.1f} |")
for p in cj["points"]:
    if p["offset"] in (-3, 0):
        k = p["k"]
        st = [((s, r, t), cl) for s, r, t, cl in p["statements"]]
        out += ["", f"### Certainty sheet at k = {k} (offset {p['offset']:+d})", ""]
        for i, (a, cl) in enumerate(st, 1):
            out.append(f"- S{i}. {render_statement(c, a, 'plain')} -> **{LABELS[cl]}**")
        ans = ceiling_answer(build_prompt(c, frags[:k], st, "plain"))
        out += ["", f"Translator-ceiling verdict: **{ans['culprit']}**. One valid account:", ""]
        out += [f"- {n}: " + " -> ".join(rs) for n, rs in ans["account"].items()]
out += ["", "## Hidden truth (never shown to the reader)", ""]
for s in range(c.S):
    out.append(f"- {c.names[s]}: " + " -> ".join(c.rooms[r] for r in world.paths[s]))
out.append(f"\nCulprit: **{c.names[world.culprit]}**.")
print("\n".join(out))
