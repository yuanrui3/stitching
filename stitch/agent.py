"""The "with solver" arm: a short tool loop around llm.call_model.

The model gets the item's prompt plus a note about the `solve` tool. Each turn is one
ledger row (with its turn number); the item's cost is the sum. Every tool call is kept,
input and output, so the translation can be audited.
"""
from __future__ import annotations

import json

from . import llm
from .solver_tool import (LAST_TURN_NOTE, SOLVER_PROMPT_NOTE, anthropic_tool, gemini_tool,
                          run_tool)

MAX_TURNS = 8


def solve_with_tool(client, ledger, *, phase: str, run: str, item: str, model: str, effort: str,
                    case, system: str, prompt: str, schema: dict | None, max_tokens: int,
                    n_reports: int, max_turns: int = MAX_TURNS) -> dict:
    gem = isinstance(client, llm.GeminiClient)
    text_prompt = prompt + SOLVER_PROMPT_NOTE.format(n=n_reports)
    if gem:
        messages = [{"role": "user", "parts": [{"text": text_prompt}]}]
        tools = [gemini_tool(case)]
        turn_schema = None     # Gemini: the JSON shape is asked for in the prompt only
    else:
        messages = [{"role": "user", "content": text_prompt}]
        tools = [anthropic_tool(case)]
        turn_schema = schema
    total = {"cost_usd": 0.0, "input_tokens": 0, "output_tokens": 0, "cache_read_tokens": 0,
             "seconds": 0.0}
    log, r = [], None
    for turn in range(1, max_turns + 1):
        r = llm.call_model(client, ledger, phase=phase, run=run, item=item, model=model,
                           effort=effort, system=system, prompt=text_prompt, schema=turn_schema,
                           max_tokens=max_tokens, messages=messages, tools=tools, turn=turn)
        for k in total:
            total[k] += r.get(k) or 0
        if not r["tool_calls"]:
            break
        results = []
        for c in r["tool_calls"]:
            out, err = run_tool(case, c["input"] or {})
            log.append({"turn": turn, "input": c["input"], "output": out, "is_error": err})
            results.append((c, out, err))
        last = turn + 1 == max_turns
        if gem:
            messages.append(r["content"])
            messages.append({"role": "user", "parts": [
                {"functionResponse": {**({"id": c["id"]} if c.get("id") else {}),
                                      "name": c["name"], "response": out}}
                for c, out, _ in results] + ([{"text": LAST_TURN_NOTE}] if last else [])})
        else:
            messages.append({"role": "assistant", "content": r["content"]})
            messages.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": c["id"], "content": json.dumps(out),
                 **({"is_error": True} if err else {})}
                for c, out, err in results] + ([{"type": "text", "text": LAST_TURN_NOTE}]
                                               if last else [])})
    return {"text": r["text"], "stop_reason": r["stop_reason"],
            "cost_usd": total["cost_usd"], "input_tokens": total["input_tokens"],
            "output_tokens": total["output_tokens"], "cache_read_tokens": total["cache_read_tokens"],
            "cache_write_tokens": 0, "model_served": r["model_served"],
            "request_id": r["request_id"], "seconds": round(total["seconds"], 2),
            "turns": turn, "tool_calls": log}
