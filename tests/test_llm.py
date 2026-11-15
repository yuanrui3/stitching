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
