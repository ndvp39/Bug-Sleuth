"""Unit tests for AgentNavigator."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bugsleuth.agents.agent_navigator import (
    AgentNavigator,
    FileEntry,
    NavigatorOutput,
    RepoNotFoundError,
)


def _make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "main.py").write_text("x = 1\n")
    tests = repo / "tests"
    tests.mkdir()
    (tests / "test_main.py").write_text("def test_x(): assert True\n")
    contrib = repo / "contrib"
    contrib.mkdir()
    (contrib / "__init__.py").write_text("def tenumerate(): pass\n")
    return repo


def _make_graph(tmp_path: Path, repo: Path) -> Path:
    graph = {
        "nodes": [
            {"id": "contrib", "file": "contrib/__init__.py",
             "type": "module", "community": 10},
            {"id": "contrib.tenumerate", "file": "contrib/__init__.py",
             "type": "function", "community": 10},
            {"id": "tests.test_contrib", "file": "tests/test_main.py",
             "type": "module", "community": 17},
            {"id": "main", "file": "main.py",
             "type": "module", "community": 0},
        ],
        "edges": [],
        "analysis": {"hubs": [], "bridges": [], "god_nodes": []},
    }
    gj = tmp_path / "graph.json"
    gj.write_text(json.dumps(graph), encoding="utf-8")
    return gj


def test_run_returns_navigator_output(tmp_path):
    repo = _make_repo(tmp_path)
    gj = _make_graph(tmp_path, repo)
    nav = AgentNavigator(str(repo), str(gj), mode="naive")
    out = nav.run("tqdm/1")
    assert isinstance(out, NavigatorOutput)
    assert out.bug_id == "tqdm/1"
    assert out.mode == "naive"


def test_naive_mode_returns_all_files(tmp_path):
    repo = _make_repo(tmp_path)
    gj = _make_graph(tmp_path, repo)
    nav = AgentNavigator(str(repo), str(gj), mode="naive")
    out = nav.run("tqdm/1")
    assert len(out.scoped_files) == len(out.all_files)
    assert len(out.all_files) == 3  # main.py, tests/test_main.py, contrib/__init__.py


def test_graph_guided_scopes_to_hot_communities(tmp_path):
    repo = _make_repo(tmp_path)
    gj = _make_graph(tmp_path, repo)
    nav = AgentNavigator(str(repo), str(gj), mode="graph_guided")
    out = nav.run("tqdm/1")
    scoped_rels = [f.relative_path for f in out.scoped_files]
    assert any("contrib" in p for p in scoped_rels)
    assert len(out.scoped_files) < len(out.all_files)


def test_graph_guided_sets_community_ids(tmp_path):
    repo = _make_repo(tmp_path)
    gj = _make_graph(tmp_path, repo)
    nav = AgentNavigator(str(repo), str(gj), mode="graph_guided")
    out = nav.run("tqdm/1")
    assert 10 in out.graph_community_ids
    assert 17 in out.graph_community_ids


def test_missing_repo_raises(tmp_path):
    gj = _make_graph(tmp_path, tmp_path / "nonexistent")
    nav = AgentNavigator(str(tmp_path / "nonexistent"), str(gj))
    with pytest.raises(RepoNotFoundError):
        nav.run("tqdm/1")


def test_missing_graph_falls_back_to_all_files(tmp_path):
    repo = _make_repo(tmp_path)
    nav = AgentNavigator(str(repo), str(tmp_path / "no_graph.json"),
                         mode="graph_guided")
    out = nav.run("tqdm/1")
    assert len(out.scoped_files) == len(out.all_files)
    assert out.graph_community_ids == []


def test_to_dict_contains_required_keys(tmp_path):
    repo = _make_repo(tmp_path)
    gj = _make_graph(tmp_path, repo)
    nav = AgentNavigator(str(repo), str(gj), mode="naive")
    d = nav.run("tqdm/1").to_dict()
    for key in ("repo_path", "bug_id", "mode", "total_files",
                "scoped_files", "scoped_paths", "graph_community_ids"):
        assert key in d, f"missing key: {key}"


def test_is_test_flag_set_correctly(tmp_path):
    repo = _make_repo(tmp_path)
    gj = _make_graph(tmp_path, repo)
    nav = AgentNavigator(str(repo), str(gj), mode="naive")
    out = nav.run("tqdm/1")
    for f in out.all_files:
        if "test" in f.relative_path:
            assert f.is_test
        else:
            assert not f.is_test
