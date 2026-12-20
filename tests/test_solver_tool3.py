"""The draft compact solve-tool format (solver3): round trips, the coverage check, same answers."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.build import build_case, load_case  # noqa: E402
from stitch.fragments import compile_all  # noqa: E402
from stitch.solver_tool import InputError, run_tool, to_input  # noqa: E402
from stitch.solver_tool3 import parse_lines, render_compact, run_tool3  # noqa: E402


def _norm(cons):
    return {frozenset((s, frozenset(lits)) for s, lits in c) for c in cons}


def test_round_trip_and_same_answers():
    for width in (1, 2, 3):
        cj = json.loads(json.dumps(build_case("dev", 5, width)))
        world, frags = load_case(cj)
        case = world.case
        k = cj["points"][-1]["k"]
        lines = render_compact(case, frags[:k])
        assert len(lines) == k
        assert _norm(parse_lines(case, lines, k)) == _norm(compile_all(case, frags[:k]))
        q = [{"suspect": case.names[0], "room": case.rooms[0], "step": 1}]
        a, err_a = run_tool3(case, {"lines": lines, "queries": q}, k)
        b, err_b = run_tool(case, {**to_input(case, compile_all(case, frags[:k])), "queries": q})
        assert not err_a and not err_b and a["possible_culprits"] == b["possible_culprits"]
        assert a["queries"] == b["queries"]


def test_missing_reports_are_refused_by_number():
    cj = json.loads(json.dumps(build_case("dev", 6, 2)))
    world, frags = load_case(cj)
    case = world.case
    k = cj["points"][-1]["k"]
    lines = render_compact(case, frags[:k])
    out, is_error = run_tool3(case, {"lines": lines[:-2]}, k)
    assert is_error and f"{k - 1}, {k}" in out["error"] and "2 report(s) missing" in out["error"]


def test_bad_lines_are_explained():
    cj = json.loads(json.dumps(build_case("dev", 6, 2)))
    case = load_case(cj)[0].case
    name, room = case.names[0], case.rooms[0]
    for line, words in ((f"1 {name}@{room}@1", "expected 'number: facts'"),
                        (f"1: Nobodyknown@{room}@1", "unknown person"),
                        (f"1: {name}@nowhere@1", "unknown place"),
                        (f"1: {name}@{room}@99", "outside"),
                        (f"1: {name}@{room}@1 & {case.names[1]}@{room}@2 | {name}@{room}@3",
                         "about one person")):
        try:
            parse_lines(case, [line])
            assert False, line
        except InputError as e:
            assert words in str(e), (line, str(e))
    cons = parse_lines(case, [f"1: nobody@{room}@2"])
    assert len(cons) == case.S and all(c[0][1] == ((0, 1, False),) for c in cons)


def test_solver3b_someone_there_and_joined_people():
    """solver3b (2026-12-19, from the Gemini dev check): !nobody, and & across people
    in a line without |, which splits into one constraint per fact."""
    cj = json.loads(json.dumps(build_case("dev", 6, 2)))
    case = load_case(cj)[0].case
    room = case.rooms[0]
    (c,) = parse_lines(case, [f"1: !nobody@{room}@2"])
    assert len(c) == case.S and all(lits == ((0, 1, True),) for _, lits in c)
    every = " & ".join(f"!{n}@{room}@2" for n in case.names)
    assert _norm(parse_lines(case, [f"1: {every}"])) == _norm(parse_lines(case, [f"1: nobody@{room}@2"]))
    two = parse_lines(case, [f"1: {case.names[0]}@{room}@1 & {case.names[1]}@{room}@2"])
    assert _norm(two) == {frozenset({(0, frozenset({(0, 0, True)}))}),
                          frozenset({(1, frozenset({(0, 1, True)}))})}


def test_agent_loop_with_solver3(tmp_path):
    """The solver arm with --tool solver3: compact lines in, the same truth out; a dropped
    report is refused and named."""
    from test_solver_tool import _items, _ScriptedClient
    from stitch import agent, llm
    from stitch.ceiling import ceiling_answer
    from stitch.solver_tool3 import translation_diff3
    it = _items()[3]
    case = it["_case"]
    # one line per parsed constraint, numbered 1..n, written the way a perfect translator would
    lines = [f"{i}: " + " | ".join(" & ".join(
        f"{'' if pos else '!'}{case.names[s]}@{case.rooms[r]}@{t + 1}" for r, t, pos in lits)
        for s, lits in con) for i, con in enumerate(it["_cons"], 1)]
    q = [{"suspect": case.names[s], "room": case.rooms[r], "step": t + 1} for (s, r, t), _ in it["_statements"]]
    final = json.dumps(ceiling_answer(it["prompt"]))
    n = len(lines)
    client = _ScriptedClient({"lines": lines, "queries": q}, final)
    led = llm.Ledger(tmp_path / "calls.jsonl")
    r = agent.solve_with_tool(client, led, phase="stage2", run="t", item=it["item_id"],
                              model="claude-haiku-5-5", effort="medium", case=case, system="s",
                              prompt=it["prompt"], schema=None, max_tokens=1000, n_reports=n,
                              tool="solver3")
    assert r["turns"] == 2 and r["text"] == final
    call = r["tool_calls"][0]
    assert not call["is_error"] and call["output"]["consistent"]
    d = translation_diff3(case, {"lines": lines}, it["_cons"])
    assert d["missing"] == 0 and d["extra"] == 0
    out, err = run_tool3(case, {"lines": lines[1:], "queries": q}, n)
    assert err and "1 report(s) missing: 1." in out["error"]
    led.close()
