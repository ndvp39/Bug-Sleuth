"""Unit tests for token_tracker (Task 5.1)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bugsleuth.services.token_tracker import CallRecord, ModeTotals, TokenTracker


def _tracker_with_records() -> TokenTracker:
    t = TokenTracker()
    t.record("analyst",  "graph_guided", input_tokens=3960, output_tokens=663, files_read=2)
    t.record("rewriter", "graph_guided", input_tokens=512,  output_tokens=256, files_read=1)
    t.record("analyst",  "naive",        input_tokens=18000, output_tokens=900, files_read=15)
    t.record("rewriter", "naive",        input_tokens=3200,  output_tokens=400, files_read=5)
    return t


def test_record_returns_call_record():
    t = TokenTracker()
    rec = t.record("analyst", "graph_guided", 100, 50)
    assert isinstance(rec, CallRecord)
    assert rec.agent == "analyst"
    assert rec.mode == "graph_guided"
    assert rec.input_tokens == 100
    assert rec.output_tokens == 50


def test_call_record_total_tokens():
    rec = CallRecord("analyst", "graph_guided", 300, 100)
    assert rec.total_tokens == 400


def test_all_records_returns_copies():
    t = _tracker_with_records()
    assert len(t.all_records()) == 4


def test_totals_sums_correct_mode():
    t = _tracker_with_records()
    gg = t.totals("graph_guided")
    assert gg.calls == 2
    assert gg.input_tokens == 3960 + 512
    assert gg.output_tokens == 663 + 256
    assert gg.total_tokens == (3960 + 512 + 663 + 256)
    assert gg.files_read == 3


def test_totals_naive_mode():
    t = _tracker_with_records()
    n = t.totals("naive")
    assert n.calls == 2
    assert n.input_tokens == 18000 + 3200
    assert n.files_read == 20


def test_totals_unknown_mode_returns_zeros():
    t = _tracker_with_records()
    unknown = t.totals("nonexistent")
    assert unknown.calls == 0
    assert unknown.total_tokens == 0


def test_modes_returns_insertion_order():
    t = _tracker_with_records()
    assert t.modes() == ["graph_guided", "naive"]


def test_modes_empty_tracker():
    t = TokenTracker()
    assert t.modes() == []


def test_summary_is_string():
    t = _tracker_with_records()
    s = t.summary()
    assert isinstance(s, str)
    assert "graph_guided" in s
    assert "naive" in s


def test_summary_contains_all_agents():
    t = _tracker_with_records()
    s = t.summary()
    assert "analyst" in s
    assert "rewriter" in s


def test_summary_contains_token_counts():
    t = _tracker_with_records()
    s = t.summary()
    assert "3,960" in s  # formatted with comma
    assert "18,000" in s


def test_mode_totals_to_dict_keys():
    mt = ModeTotals(mode="graph_guided", calls=2, input_tokens=100, output_tokens=50)
    d = mt.to_dict()
    for key in ("mode", "calls", "input_tokens", "output_tokens", "total_tokens", "files_read"):
        assert key in d


def test_save_json_creates_file(tmp_path):
    t = _tracker_with_records()
    out = str(tmp_path / "tokens.json")
    t.save_json(out)
    assert Path(out).exists()
    data = json.loads(Path(out).read_text(encoding="utf-8"))
    assert "records" in data
    assert "totals" in data
    assert len(data["records"]) == 4


def test_save_md_creates_file(tmp_path):
    t = _tracker_with_records()
    out = str(tmp_path / "tokens.md")
    t.save_md(out)
    assert Path(out).exists()
    content = Path(out).read_text(encoding="utf-8")
    assert "Token Usage Summary" in content


def test_files_read_zero_by_default():
    t = TokenTracker()
    rec = t.record("analyst", "graph_guided", 100, 50)
    assert rec.files_read == 0


def test_timestamp_is_set():
    t = TokenTracker()
    rec = t.record("analyst", "graph_guided", 100, 50)
    assert rec.timestamp != ""
