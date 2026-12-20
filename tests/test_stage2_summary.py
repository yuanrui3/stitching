"""Prediction 3 scoring in the Stage 2 summary, on synthetic score rows."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from stitch.stage2_summary import stage2_tables  # noqa: E402
from stitch.stats import fmt, ratio_ci  # noqa: E402


def _rows(acc_by_size, arm_extra=None, worlds=6):
    rows = []
    for w in range(worlds):
        for size, acc in acc_by_size.items():
            for i, off in enumerate((-1, 0)):
                for style in ("plain", "formal"):
                    ok = ((w * 4 + i * 2 + (style == "formal")) % 10) < acc * 10
                    r = {"case_id": f"s2-test-{100000 + w:06d}-w2", "size": size, "offset": off,
                         "width": 2, "style": style, "verdict_correct": ok, "verdict_over": False,
                         "verdict_under": False, "verdict_wrong_name": False,
                         "sheet_correct": 12 if ok else 10, "sheet_n": 12, "account_valid": True}
                    if arm_extra:
                        r.update(arm_extra(ok))
                    rows.append(r)
    return rows


def _run(rows, arm):
    out = []
    stage2_tables(rows, {"arm": arm}, lambda *a, **k: None, out.append, fmt, ratio_ci)
    return "\n".join(out)


def test_alone_degrades_when_accuracy_falls_with_size():
    text = _run(_rows({100: 1.0, 300: 0.9, 1000: 0.6, 3000: 0.3}), "alone")
    assert '"degrades"' in text and "holds (needs the CI above 0)" in text
    text = _run(_rows({100: 0.8, 300: 0.8, 1000: 0.8, 3000: 0.8}), "alone")
    assert "does not hold (needs the CI above 0)" in text


def test_solver_flat_and_translation_share():
    extra = lambda ok: {"translation_exact": ok, "n_tool_calls": 1}  # noqa: E731  every error inexact
    text = _run(_rows({100: 0.9, 300: 0.9, 1000: 0.9, 3000: 0.8}, extra), "solver")
    assert "; holds (needs ≤ 10)" in text and "does not hold (needs ≤ 10)" not in text
    assert "(100%) have a fullest translation that is not exact" in text and "holds (needs ≥ 80%)" in text
    text = _run(_rows({100: 1.0, 300: 0.9, 1000: 0.6, 3000: 0.3}, extra), "solver")
    assert "does not hold (needs ≤ 10)" in text


# ---- regression fixture: archived Haiku Stage 2 scores, worlds 100006-100009 (no new calls) ----
import json  # noqa: E402
import random  # noqa: E402
import re  # noqa: E402

import pytest  # noqa: E402

from stitch.stats import snap_lags  # noqa: E402

ARCHIVE = pathlib.Path(__file__).resolve().parents[1] / "runs" / "s2-haiku" / "scores.jsonl"
FIXTURE_WORLDS = ("100006", "100007", "100008", "100009")


def _archived():
    rows = [json.loads(x) for x in ARCHIVE.read_text(encoding="utf-8").splitlines() if x.strip()]
    return [r for r in rows if r["case_id"].split("-")[2] in FIXTURE_WORLDS]


def _pair_counts(rows):
    """Per size: (both right, complete pairs, one-side-missing cell) from the pair table."""
    text = _run(rows, "alone")
    sec = text.split("## Matched pairs")[1].split("\n## ")[0]
    return {m[0]: (m[1], m[2], m[3]) for m in
            re.findall(r"\| ([\d,]+) reports \| .*?\((\d+) of \d+\) \| (\d+) \| ([^|]+) \|", sec)}


@pytest.mark.skipif(not ARCHIVE.exists(), reason="archived Haiku Stage 2 scores not present")
def test_pair_counts_ignore_row_order():
    rows = _archived()
    assert len(rows) == 72  # 4 worlds x 3 widths x 3 sizes x 2 offsets (one rendering per case)
    base = _pair_counts(rows)
    assert base == {"100": ("1", "12", "0"), "300": ("1", "12", "0"), "1,000": ("0", "12", "0")}
    for seed in range(32):
        rr = rows[:]
        random.Random(seed).shuffle(rr)
        assert _pair_counts(rr) == base
    assert _pair_counts(rows[::-1]) == base


@pytest.mark.skipif(not ARCHIVE.exists(), reason="archived Haiku Stage 2 scores not present")
def test_one_side_missing_is_counted_not_scored():
    rows = _archived()
    drop = next(i for i, r in enumerate(rows) if r["size"] == 300 and r["offset"] == 0)
    got = _pair_counts(rows[:drop] + rows[drop + 1:])
    assert got["300"] == ("1", "11", "1 with only N − 1")
    assert got["100"] == ("1", "12", "0")


@pytest.mark.skipif(not ARCHIVE.exists(), reason="archived Haiku Stage 2 scores not present")
def test_snap_lags_refuses_cases_across_sizes():
    with pytest.raises(ValueError):
        snap_lags(_archived())
    one_size = [r for r in _archived() if r["size"] == 100]
    snap_lags(one_size)  # a single size per case is fine
