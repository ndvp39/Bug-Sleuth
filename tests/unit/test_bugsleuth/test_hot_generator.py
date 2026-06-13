"""Unit tests for hot_generator (Task F/A extension)."""

from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import patch

import pytest

from bugsleuth.services.hot_generator import (
    _file_to_node_prefix,
    _find_hot_nodes,
    _run_git_diff,
    generate_hot_md,
)


def _graph(tmp_path: Path) -> Path:
    data = {
        "nodes": [
            {"id": "contrib", "file": "contrib/__init__.py",
             "type": "module", "community": 10},
            {"id": "contrib.tenumerate", "file": "contrib/__init__.py",
             "type": "function", "community": 10},
            {"id": "tests.tests_contrib", "file": "tests/tests_contrib.py",
             "type": "module", "community": 17},
            {"id": "std", "file": "std.py",
             "type": "module", "community": 1},
        ],
        "edges": [],
        "analysis": {
            "hubs": ["std"],
            "bridges": ["contrib"],
            "god_nodes": ["std"],
        },
    }
    p = tmp_path / "graph.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return p


def test_file_to_node_prefix_regular_file():
    assert _file_to_node_prefix("tqdm/std.py") == "tqdm.std"


def test_file_to_node_prefix_init_file():
    assert _file_to_node_prefix("tqdm/contrib/__init__.py") == "tqdm.contrib"


def test_file_to_node_prefix_top_level():
    assert _file_to_node_prefix("std.py") == "std"


def test_find_hot_nodes_matches_prefix(tmp_path):
    gj = _graph(tmp_path)
    data = json.loads(gj.read_text(encoding="utf-8"))
    impl, tests = _find_hot_nodes(data, ["contrib"])
    impl_ids = [n["id"] for n in impl]
    assert "contrib" in impl_ids
    assert "contrib.tenumerate" in impl_ids


def test_find_hot_nodes_separates_tests(tmp_path):
    gj = _graph(tmp_path)
    data = json.loads(gj.read_text(encoding="utf-8"))
    impl, tests = _find_hot_nodes(data, ["contrib", "tests.tests_contrib"])
    test_ids = [n["id"] for n in tests]
    impl_ids = [n["id"] for n in impl]
    assert "tests.tests_contrib" in test_ids
    assert "tests.tests_contrib" not in impl_ids


def test_find_hot_nodes_empty_prefix(tmp_path):
    gj = _graph(tmp_path)
    data = json.loads(gj.read_text(encoding="utf-8"))
    impl, tests = _find_hot_nodes(data, [])
    assert impl == []
    assert tests == []


def test_run_git_diff_returns_list_on_failure():
    result = _run_git_diff("/nonexistent/path", "abc123")
    assert isinstance(result, list)


def test_generate_hot_md_creates_file(tmp_path):
    gj = _graph(tmp_path)
    out = tmp_path / "hot_auto.md"
    with patch("bugsleuth.services.hot_generator._run_git_diff",
               return_value=["contrib/__init__.py", "tests/tests_contrib.py"]):
        generate_hot_md(str(gj), str(tmp_path), "abc123", str(out))
    assert out.exists()


def test_generate_hot_md_contains_impl_nodes(tmp_path):
    gj = _graph(tmp_path)
    out = tmp_path / "hot_auto.md"
    with patch("bugsleuth.services.hot_generator._run_git_diff",
               return_value=["contrib/__init__.py"]):
        content = generate_hot_md(str(gj), str(tmp_path), "abc123", str(out))
    assert "contrib" in content


def test_generate_hot_md_marks_bridge_nodes(tmp_path):
    gj = _graph(tmp_path)
    out = tmp_path / "hot_auto.md"
    with patch("bugsleuth.services.hot_generator._run_git_diff",
               return_value=["contrib/__init__.py"]):
        content = generate_hot_md(str(gj), str(tmp_path), "abc123", str(out))
    assert "YES" in content  # contrib is a bridge


def test_generate_hot_md_no_changed_files(tmp_path):
    gj = _graph(tmp_path)
    out = tmp_path / "hot_auto.md"
    with patch("bugsleuth.services.hot_generator._run_git_diff",
               return_value=[]):
        content = generate_hot_md(str(gj), str(tmp_path), "abc123", str(out))
    assert "none detected" in content


def test_generate_hot_md_returns_string(tmp_path):
    gj = _graph(tmp_path)
    out = tmp_path / "hot_auto.md"
    with patch("bugsleuth.services.hot_generator._run_git_diff",
               return_value=["contrib/__init__.py"]):
        result = generate_hot_md(str(gj), str(tmp_path), "abc123", str(out))
    assert isinstance(result, str)
    assert len(result) > 0
