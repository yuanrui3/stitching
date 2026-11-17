"""Google Gemini API over plain HTTPS (standard library only, no extra dependency).

The key comes from GEMINI_API_KEY in the environment (or, on Windows, the user-level
environment) and is sent only in the x-goog-api-key header to Google's endpoint, never
in a URL, a log line or a file.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = "https://generativelanguage.googleapis.com/v1beta"


def gemini_key() -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key and sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                key, _ = winreg.QueryValueEx(h, "GEMINI_API_KEY")
        except OSError:
            key = None
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set in the environment.")
    return key


class GeminiError(RuntimeError):
    def __init__(self, status: int, body: str):
        super().__init__(f"HTTP {status}: {body[:500]}")
        self.status, self.body = status, body


def _request(method: str, path: str, body: dict | None = None, timeout: float = 600.0) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"{BASE}/{path}", data=data, method=method,
                                 headers={"x-goog-api-key": gemini_key(),
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise GeminiError(e.code, e.read().decode(errors="replace")) from None


def list_models() -> list[dict]:
    out, token = [], None
    while True:
        page = _request("GET", "models?pageSize=1000" + (f"&pageToken={token}" if token else ""))
        out += page.get("models", [])
        token = page.get("nextPageToken")
        if not token:
            return out


def retry_delay(err: GeminiError) -> float | None:
    """Seconds Google asks us to wait on a 429, or None if it gives no hint."""
    try:
        for d in json.loads(err.body)["error"].get("details", []):
            if d.get("@type", "").endswith("RetryInfo"):
                return float(d["retryDelay"].rstrip("s"))
    except (ValueError, KeyError, TypeError):
        pass
    return None


def quota_ids(err: GeminiError) -> list[str]:
    """Quota names from a 429 body, e.g. GenerateRequestsPerMinutePerProjectPerModel-FreeTier."""
    try:
        out = []
        for d in json.loads(err.body)["error"].get("details", []):
            if d.get("@type", "").endswith("QuotaFailure"):
                out += [v.get("quotaId", "") for v in d.get("violations", [])]
        return out
    except (ValueError, KeyError, TypeError):
        return []


def daily_quota_exhausted(err: GeminiError) -> bool:
    return err.status == 429 and ("PerDay" in err.body or
                                  any("PerDay" in q for q in quota_ids(err)))


class QuotaExhausted(RuntimeError):
    """The project's daily request quota for this model is used up; resume tomorrow."""


def generate(model: str, system: str, prompt: str, schema: dict | None, max_output_tokens: int,
             thinking: dict | None = None, max_wait: float = 900.0,
             events: list | None = None, contents: list | None = None,
             tools: list | None = None) -> dict:
    """One generateContent call; waits out per-minute 429s and 5xx, raises QuotaExhausted
    on a daily 429. Returns the raw response JSON. Each wait is appended to `events`."""
    cfg = {"maxOutputTokens": max_output_tokens}
    if schema is not None:
        cfg["responseMimeType"] = "application/json"
        cfg["responseJsonSchema"] = schema
    if thinking:
        cfg["thinkingConfig"] = thinking
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": contents or [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": cfg}
    if tools:
        body["tools"] = tools
    waited = 0.0
    while True:
        try:
            return _request("POST", f"models/{model}:generateContent", body)
        except GeminiError as e:
            if events is not None:
                events.append({"status": e.status, "quota": quota_ids(e)})
            if daily_quota_exhausted(e):
                raise QuotaExhausted(f"daily quota used up: {quota_ids(e)}") from None
            if e.status == 429 and waited < max_wait:
                d = (retry_delay(e) or 30.0) + 1.0
                time.sleep(d)
                waited += d
                continue
            if e.status in (500, 503) and waited < max_wait:
                time.sleep(20.0)
                waited += 20.0
                continue
            raise


def response_text(resp: dict) -> str:
    try:
        parts = resp["candidates"][0]["content"].get("parts", [])
    except (KeyError, IndexError):
        return ""
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def response_usage(resp: dict) -> tuple[int, int, int, int]:
    """(prompt, cached, visible output, thinking) token counts."""
    u = resp.get("usageMetadata", {})
    return (u.get("promptTokenCount", 0), u.get("cachedContentTokenCount", 0),
            u.get("candidatesTokenCount", 0), u.get("thoughtsTokenCount", 0))


def response_content(resp: dict) -> dict:
    """The model's turn, verbatim (thought signatures included), for multi-turn calls."""
    try:
        return resp["candidates"][0]["content"]
    except (KeyError, IndexError):
        return {"role": "model", "parts": []}


def function_calls(resp: dict) -> list[dict]:
    return [{"id": p["functionCall"].get("id"), "name": p["functionCall"].get("name"),
             "input": p["functionCall"].get("args", {})}
            for p in response_content(resp).get("parts", []) if "functionCall" in p]


def finish_reason(resp: dict) -> str:
    try:
        return resp["candidates"][0].get("finishReason", "UNKNOWN")
    except (KeyError, IndexError):
        return resp.get("promptFeedback", {}).get("blockReason", "NO_CANDIDATE")
