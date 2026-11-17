"""The `solve` tool and the with-solver tool loop (no network)."""
import json
import pathlib
import sys
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch import agent, llm  # noqa: E402
from stitch.build import build_case  # noqa: E402
from stitch.ceiling import ceiling_answer  # noqa: E402
from stitch.items import iter_items  # noqa: E402
from stitch.solver_tool import run_tool, to_input, translation_diff  # noqa: E402


def _items():
    return list(iter_items(build_case("dev", 2, 2), ("plain",)))


def test_perfect_translation_reproduces_the_truth():
    for it in _items():
        case = it["_case"]
        atoms = [a for a, _ in it["_statements"]]
        out, err = run_tool(case, to_input(case, it["_cons"], atoms))
        assert not err and out["consistent"]
        want = ceiling_answer(it["prompt"])
        culprit = out["possible_culprits"][0] if len(out["possible_culprits"]) == 1 else "undetermined"
        assert culprit == want["culprit"]
        assert [q["status"] for q in out["queries"]] == [want["statements"][f"S{i}"]
                                                        for i in range(1, len(atoms) + 1)]
        d = translation_diff(case, to_input(case, it["_cons"]), it["_cons"])
        assert d["missing"] == 0 and d["extra"] == 0


def test_bad_input_is_an_error_not_a_crash():
    case = _items()[0]["_case"]
    for bad in ({"constraints": [{"any_of": [{"suspect": "Nobody", "facts": [
                    {"room": case.rooms[0], "step": 1, "holds": True}]}]}], "queries": []},
                {"constraints": [{"any_of": [{"suspect": case.names[0], "facts": [
                    {"room": case.rooms[0], "step": 99, "holds": True}]}]}], "queries": []},
                {"constraints": [{"any_of": []}], "queries": []},
                {"constraints": "all of them"}):
        out, err = run_tool(case, bad)
        assert err and "error" in out


def test_wrong_translation_is_measured():
    it = _items()[-1]
    case = it["_case"]
    inp = to_input(case, it["_cons"][1:])          # one report left out
    d = translation_diff(case, inp, it["_cons"])
    assert d["missing"] >= 1 and d["extra"] == 0


class _ScriptedClient:
    """Turn 1 calls the tool with a perfect translation; turn 2 answers."""

    def __init__(self, tool_input, final_text):
        self.turns, self._in, self._final = 0, tool_input, final_text
        self.messages = SimpleNamespace(stream=self._stream)
        self.seen = []

    def _stream(self, *, model, max_tokens, system, messages, output_config, tools=None):
        self.turns += 1
        self.seen.append((len(messages), bool(tools)))
        if self.turns == 1:
            content = [SimpleNamespace(type="tool_use", id="tu1", name="solve", input=self._in)]
            stop = "tool_use"
        else:
            content = [SimpleNamespace(type="text", text=self._final)]
            stop = "end_turn"
        msg = SimpleNamespace(id="m", content=content, stop_reason=stop, model=model,
                              _request_id="r", usage=SimpleNamespace(
                                  input_tokens=3000, output_tokens=500,
                                  cache_creation_input_tokens=0, cache_read_input_tokens=0))

        class _Ctx:
            def __enter__(self_inner):
                return SimpleNamespace(get_final_message=lambda: msg)

            def __exit__(self_inner, *a):
                return False
        return _Ctx()


def test_tool_loop_books_every_turn(tmp_path):
    it = _items()[3]
    case = it["_case"]
    final = json.dumps(ceiling_answer(it["prompt"]))
    client = _ScriptedClient(to_input(case, it["_cons"], [a for a, _ in it["_statements"]]), final)
    led = llm.Ledger(tmp_path / "calls.jsonl")
    r = agent.solve_with_tool(client, led, phase="stage1", run="t", item=it["item_id"],
                              model="claude-haiku-5-5", effort="medium", case=case, system="s",
                              prompt=it["prompt"], schema=None, max_tokens=1000, n_reports=it["k"])
    assert r["turns"] == 2 and r["text"] == final
    assert len(r["tool_calls"]) == 1 and not r["tool_calls"][0]["is_error"]
    assert client.seen == [(1, True), (3, True)]           # prompt; then + assistant + tool result
    rows = [json.loads(x) for x in (tmp_path / "calls.jsonl").read_text().splitlines()]
    assert [x["turn"] for x in rows] == [1, 2]
    assert r["cost_usd"] == sum(x["cost_usd"] for x in rows)
    led.close()
