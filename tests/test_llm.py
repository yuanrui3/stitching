"""The cost ledger and spending caps (no network)."""
import json
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch import llm  # noqa: E402


def test_cost_arithmetic():
    assert llm.call_cost("claude-opus-5-5", 1_000_000, 0, 0, 0) == pytest.approx(4.0)
    assert llm.call_cost("claude-opus-5-5", 0, 0, 0, 1_000_000) == pytest.approx(20.0)
    assert llm.call_cost("claude-opus-5-5", 0, 0, 1_000_000, 0) == pytest.approx(0.20)
    assert llm.call_cost("claude-haiku-5-5", 3000, 0, 0, 8000) == pytest.approx(0.0043)
    assert llm.call_cost("claude-haiku-5-5", 3000, 0, 0, 8000, batch=True) == pytest.approx(0.00215)
    # long prompts on Haiku 5.5 are priced higher
    assert llm.call_cost("claude-haiku-5-5", 200_000, 0, 0, 0) == pytest.approx(0.10)


def test_caps_refuse_before_spending(tmp_path):
    led = llm.Ledger(tmp_path / "calls.jsonl", caps={"pilot": 1.0, "project": 2.0})
    r = led.reserve("pilot", 0.6)
    with pytest.raises(llm.BudgetExceeded):      # 0.6 in flight + 0.6 > 1.0
        led.reserve("pilot", 0.6)
    led.settle("pilot", r, {"item": "a", "cost_usd": 0.5})
    assert led.spent()["pilot"] == pytest.approx(0.5)
    led.reserve("pilot", 0.5)                    # exactly at the cap is allowed
    with pytest.raises(llm.BudgetExceeded):      # project cap counts every phase
        led.reserve("stage1", 1.01)
    led.close()


def test_ledger_reloads_and_locks(tmp_path):
    p = tmp_path / "calls.jsonl"
    led = llm.Ledger(p, caps={"pilot": 1.0, "project": 2.0})
    with pytest.raises(RuntimeError):            # one process at a time
        llm.Ledger(p)
    led.settle("pilot", led.reserve("pilot", 0.9), {"item": "a", "cost_usd": 0.9})
    led.close()
    led2 = llm.Ledger(p, caps={"pilot": 1.0, "project": 2.0})
    assert led2.spent() == {"pilot": pytest.approx(0.9), "project": pytest.approx(0.9)}
    with pytest.raises(llm.BudgetExceeded):
        led2.reserve("pilot", 0.2)
    led2.close()
    row = json.loads(p.read_text().splitlines()[0])
    assert row["phase"] == "pilot" and "ts" in row


def test_call_model_logs_usage_and_books_failures(tmp_path):
    led = llm.Ledger(tmp_path / "calls.jsonl")
    fake = llm.FakeClient(lambda prompt: '{"culprit": "undetermined"}')
    r = llm.call_model(fake, led, phase="pilot", run="t", item="i1", model="claude-haiku-5-5",
                       effort="medium", system="s", prompt="x" * 400, schema=None, max_tokens=1000)
    assert r["stop_reason"] == "end_turn" and r["cost_usd"] > 0
    assert led.spent()["pilot"] == pytest.approx(r["cost_usd"])

    def boom(prompt):
        raise ConnectionError("dropped mid-stream")
    with pytest.raises(ConnectionError):
        llm.call_model(llm.FakeClient(boom), led, phase="pilot", run="t", item="i2",
                       model="claude-haiku-5-5", effort="medium", system="s", prompt="x",
                       schema=None, max_tokens=1000)
    rows = [json.loads(x) for x in (tmp_path / "calls.jsonl").read_text().splitlines()]
    assert rows[1]["cost_is_worst_case"] and rows[1]["cost_usd"] > 0   # booked, not lost
    led.close()


def test_key_is_never_in_ledger(tmp_path, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-not-a-real-key")
    led = llm.Ledger(tmp_path / "calls.jsonl")
    llm.call_model(llm.FakeClient(lambda p: "{}"), led, phase="pilot", run="t", item="i",
                   model="claude-haiku-5-5", effort="medium", system="s", prompt="p",
                   schema=None, max_tokens=100)
    led.close()
    assert "sk-test" not in (tmp_path / "calls.jsonl").read_text()


def test_gemini_route_books_paid_equivalent_and_quota_stops(tmp_path, monkeypatch):
    from stitch import gemini
    monkeypatch.setenv("GEMINI_API_KEY", "test-not-a-real-key")
    resp = {"candidates": [{"content": {"parts": [{"text": "thinking...", "thought": True},
                                                  {"text": '{"culprit": "undetermined"}'}]},
                            "finishReason": "STOP"}],
            "usageMetadata": {"promptTokenCount": 1000, "candidatesTokenCount": 200,
                              "thoughtsTokenCount": 1800}, "modelVersion": "gemini-3.5-flash-lite"}
    monkeypatch.setattr(gemini, "generate", lambda *a, **k: resp)
    led = llm.Ledger(tmp_path / "calls.jsonl")
    r = llm.call_model(llm.make_client("gemini-3.5-flash-lite"), led, phase="pilot", run="t",
                       item="g1", model="gemini-3.5-flash-lite", effort="medium", system="s",
                       prompt="p", schema=None, max_tokens=1000)
    assert r["text"] == '{"culprit": "undetermined"}'          # thought parts are dropped
    assert r["output_tokens"] == 2000                           # thinking counts as output
    assert r["cost_usd"] == pytest.approx((1000 * 0.30 + 2000 * 2.50) / 1e6)

    def quota(*a, **k):
        raise gemini.QuotaExhausted("daily")
    monkeypatch.setattr(gemini, "generate", quota)
    with pytest.raises(gemini.QuotaExhausted):
        llm.call_model(llm.make_client("gemini-3.5-flash-lite"), led, phase="pilot", run="t",
                       item="g2", model="gemini-3.5-flash-lite", effort="medium", system="s",
                       prompt="p", schema=None, max_tokens=1000)
    led.close()
    rows = [json.loads(x) for x in (tmp_path / "calls.jsonl").read_text().splitlines()]
    assert rows[1]["cost_usd"] == 0.0 and "QuotaExhausted" in rows[1]["error"]
    assert "test-not-a-real-key" not in (tmp_path / "calls.jsonl").read_text()


def test_quota_ids_parse():
    from stitch import gemini
    body = json.dumps({"error": {"code": 429, "details": [
        {"@type": "type.googleapis.com/google.rpc.QuotaFailure",
         "violations": [{"quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier"}]},
        {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "17s"}]}})
    err = gemini.GeminiError(429, body)
    assert gemini.quota_ids(err) == ["GenerateRequestsPerDayPerProjectPerModel-FreeTier"]
    assert gemini.daily_quota_exhausted(err) and gemini.retry_delay(err) == 17.0


def _batch_requests(n, model="claude-haiku-5-5", bad=(), max_tokens=1000):
    from stitch import batch
    return {f"i{k}": batch.request_params(model=model, effort="medium", system="s",
                                          prompt=("FAKE_ERROR " if k in bad else "") + "x" * 400,
                                          schema=None, max_tokens=max_tokens)
            for k in range(n)}


def test_batch_books_half_price_and_errors_free(tmp_path):
    from stitch import batch
    led = llm.Ledger(tmp_path / "calls.jsonl")
    fake = llm.FakeClient(lambda prompt: '{"culprit": "undetermined"}')
    br = batch.BatchRunner(fake, led, phase="stage1", run="t", model="claude-haiku-5-5",
                           effort="medium", max_tokens=1000, state_path=tmp_path / "b.jsonl",
                           poll=0, log=lambda m: None)
    out = list(br.run(_batch_requests(5, bad={3}), done=set()))
    ok = [r for _, r, e in out if r]
    assert len(out) == 5 and len(ok) == 4 and [i for i, r, e in out if e] == ["i3"]
    want = llm.call_cost("claude-haiku-5-5", ok[0]["input_tokens"], 0, 0, ok[0]["output_tokens"]) / 2
    assert ok[0]["cost_usd"] == pytest.approx(want)
    rows = [json.loads(x) for x in (tmp_path / "calls.jsonl").read_text().splitlines()]
    assert len(rows) == 5 and all(r["mode"] == "batch" for r in rows)
    assert [r["cost_usd"] for r in rows if r["item"] == "i3"] == [0.0]
    assert led.spent()["project"] == pytest.approx(sum(r["cost_usd"] for r in ok))
    assert led.headroom("stage1") == pytest.approx(100.0 - led.spent()["project"])  # nothing left reserved
    assert br.open_items() == set()
    led.close()


def test_batch_chunks_under_the_cap_and_resumes(tmp_path):
    from stitch import batch
    reqs = _batch_requests(6, model="claude-opus-5-5", max_tokens=4000)
    w = batch.worst_case(reqs["i0"])      # ~ $0.04 per item; the fake bills about half of that
    led = llm.Ledger(tmp_path / "calls.jsonl", caps={"pilot": 10.0, "project": 4.5 * w / 0.98})
    fake = llm.FakeClient(lambda prompt: "{}")
    br = batch.BatchRunner(fake, led, phase="stage1", run="t", model="claude-opus-5-5",
                           effort="medium", max_tokens=4000, state_path=tmp_path / "b.jsonl",
                           poll=0, log=lambda m: None)
    got = list(br.run(reqs, done=set()))
    assert len(got) == 6                                   # 4 fit at first, the other 2 once
    assert len(fake.messages.batches.created) == 2        # the first batch has settled
    assert led.spent()["project"] <= 4.5 * w / 0.98
    led.close()

    # a batch created but never collected (process died) is collected on rerun, not resent
    led = llm.Ledger(tmp_path / "calls2.jsonl")
    fake = llm.FakeClient(lambda prompt: "{}")
    st = tmp_path / "b2.jsonl"
    b = fake.messages.batches.create(requests=[{"custom_id": i, "params": p}
                                               for i, p in list(reqs.items())[:2]])
    st.write_text(json.dumps({"batch_id": b.id, "items": ["i0", "i1"],
                              "worst": {"i0": w, "i1": w}}) + "\n")
    br = batch.BatchRunner(fake, led, phase="stage1", run="t", model="claude-opus-5-5",
                           effort="medium", max_tokens=4000, state_path=st, poll=0, log=lambda m: None)
    got = list(br.run(reqs, done=set()))
    assert sorted(i for i, _, _ in got) == sorted(reqs)    # every item once
    assert len(fake.messages.batches.created) == 2        # the old batch plus one new one
    assert br.open_items() == set()
    led.close()


def test_spending_cap_covers_named_runs_across_processes(tmp_path):
    path = tmp_path / "calls.jsonl"
    rows = [{"phase": "stage1", "run": "a", "cost_usd": 0.50}, {"phase": "stage1", "run": "b", "cost_usd": 0.30},
            {"phase": "stage1", "run": "other", "cost_usd": 5.0}]
    path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    led = llm.Ledger(path, group={"a", "b"}, group_cap=1.0)
    assert abs(led.group_spent() - 0.80) < 1e-9                 # "other" does not count
    r = led.reserve("stage1", 0.15)
    with pytest.raises(llm.BudgetExceeded):
        led.reserve("stage1", 0.10)                              # 0.80 + 0.15 + 0.10 > 1.00
    assert abs(led.headroom("stage1") - 0.05) < 1e-9
    led.settle("stage1", r, {"run": "a", "cost_usd": 0.12})
    assert abs(led.group_spent() - 0.92) < 1e-9 and abs(led.headroom("stage1") - 0.08) < 1e-9
    led.reserve("stage1", 0.5, force=True)                       # already-committed money is booked
    assert led.headroom("stage1") < 0
    led.close()
    led = llm.Ledger(path)                                       # no group: only the usual caps
    assert led.headroom("stage1") > 50
    led.close()


def test_batch_stops_at_the_spending_cap(tmp_path):
    from stitch import batch
    reqs = _batch_requests(8, model="claude-opus-5-5", max_tokens=4000)
    w = batch.worst_case(reqs["i0"])
    cap = 2.5 * w
    led = llm.Ledger(tmp_path / "calls.jsonl", group={"t"}, group_cap=cap)
    fake = llm.FakeClient(lambda prompt: "{}")
    br = batch.BatchRunner(fake, led, phase="stage1", run="t", model="claude-opus-5-5",
                           effort="medium", max_tokens=4000, state_path=tmp_path / "b.jsonl",
                           poll=0, log=lambda m: None)
    got = []
    with pytest.raises(llm.BudgetExceeded):
        for x in br.run(reqs, done=set()):
            got.append(x)
    assert 2 <= len(got) < 8                                      # some ran, then the cap stopped it
    assert led.group_spent() <= cap
    led.close()


def test_gemini_free_tier_books_zero_and_keeps_paid_equivalent(tmp_path, monkeypatch):
    from stitch import gemini
    monkeypatch.setenv("GEMINI_API_KEY", "test-not-a-real-key")
    resp = {"candidates": [{"content": {"parts": [{"text": "{}"}]}, "finishReason": "STOP"}],
            "usageMetadata": {"promptTokenCount": 1000, "candidatesTokenCount": 200,
                              "thoughtsTokenCount": 1800}, "modelVersion": "gemini-3.5-flash-lite"}
    monkeypatch.setattr(gemini, "generate", lambda *a, **k: resp)
    monkeypatch.setattr(llm, "GEMINI_FREE_TIER", True)
    # a cap already reached on paid prices does not stop a free-tier call
    led = llm.Ledger(tmp_path / "calls.jsonl", group={"t"}, group_cap=0.0)
    r = llm.call_model(llm.make_client("gemini-3.5-flash-lite"), led, phase="stage2", run="t",
                       item="g1", model="gemini-3.5-flash-lite", effort="medium", system="s",
                       prompt="p", schema=None, max_tokens=1000)
    assert r["cost_usd"] == 0.0
    row = json.loads((tmp_path / "calls.jsonl").read_text().splitlines()[-1])
    assert row["cost_usd"] == 0.0 and row["cost_basis"] == "free tier: actual $0"
    assert row["paid_equiv_usd"] == pytest.approx((1000 * 0.30 + 2000 * 2.50) / 1e6)
    assert led.spent()["project"] == 0.0
