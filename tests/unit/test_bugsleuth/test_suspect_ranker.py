"""Unit tests for suspect_ranker (Task F/C extension)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bugsleuth.agents.agent_analyst import SuspectNode
from bugsleuth.services.suspect_ranker import RankedSuspect, rank_suspects


def _graph(tmp_path: Path, nodes: list) -> str:
    data = {
        "nodes": nodes,
        "edges": [],
        "analysis": {"hubs": [], "bridges": [], "god_nodes": []},
    }
    p = tmp_path / "graph.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return str(p)


def _suspect(node_id: str, confidence: float = 0.5) -> SuspectNode:
    return SuspectNode(
        node_id=node_id,
        file_path=f"{node_id}.py",
        line_number=10,
        confidence=confidence,
        reasoning="test",
    )


_NODES = [
    {"id": "low", "betweenness_centrality": 0.0,
     "is_bridge": False, "is_hub": False, "is_god_node": False},
    {"id": "high_central", "betweenness_centrality": 0.05,
     "is_bridge": False, "is_hub": False, "is_god_node": False},
    {"id": "bridge_node", "betweenness_centrality": 0.0,
     "is_bridge": True, "is_hub": False, "is_god_node": False},
    {"id": "god_node", "betweenness_centrality": 0.01,
     "is_bridge": True, "is_hub": True, "is_god_node": True},
]


def test_rank_suspects_returns_list(tmp_path):
    path = _graph(tmp_path, _NODES)
    result = rank_suspects([_suspect("low")], path)
    assert isinstance(result, list)
    assert all(isinstance(r, RankedSuspect) for r in result)


def test_empty_suspects_returns_empty(tmp_path):
    path = _graph(tmp_path, _NODES)
    assert rank_suspects([], path) == []


def test_sorted_by_combined_score_descending(tmp_path):
    path = _graph(tmp_path, _NODES)
    suspects = [_suspect("low"), _suspect("high_central")]
    result = rank_suspects(suspects, path)
    scores = [r.combined_score for r in result]
    assert scores == sorted(scores, reverse=True)


def test_higher_centrality_raises_score(tmp_path):
    path = _graph(tmp_path, _NODES)
    suspects = [_suspect("low", 0.9), _suspect("high_central", 0.9)]
    result = rank_suspects(suspects, path)
    by_id = {r.node_id: r for r in result}
    assert by_id["high_central"].combined_score > by_id["low"].combined_score


def test_bridge_flag_raises_score(tmp_path):
    path = _graph(tmp_path, _NODES)
    suspects = [_suspect("low", 0.8), _suspect("bridge_node", 0.8)]
    result = rank_suspects(suspects, path)
    by_id = {r.node_id: r for r in result}
    assert by_id["bridge_node"].combined_score > by_id["low"].combined_score


def test_zero_confidence_stays_zero(tmp_path):
    path = _graph(tmp_path, _NODES)
    result = rank_suspects([_suspect("god_node", 0.0)], path)
    assert result[0].combined_score == 0.0


def test_unknown_node_defaults_to_no_boost(tmp_path):
    path = _graph(tmp_path, _NODES)
    result = rank_suspects([_suspect("nonexistent", 0.7)], path)
    assert result[0].combined_score == pytest.approx(0.7)


def test_to_dict_has_required_keys(tmp_path):
    path = _graph(tmp_path, _NODES)
    result = rank_suspects([_suspect("low")], path)
    d = result[0].to_dict()
    for key in ("node_id", "file_path", "line_number", "confidence",
                "centrality", "is_bridge", "is_hub", "is_god_node",
                "combined_score", "reasoning"):
        assert key in d


def test_god_node_has_highest_score(tmp_path):
    path = _graph(tmp_path, _NODES)
    suspects = [_suspect(n["id"], 0.5) for n in _NODES]
    result = rank_suspects(suspects, path)
    assert result[0].node_id == "god_node"


def test_combined_score_rounded_in_to_dict(tmp_path):
    path = _graph(tmp_path, _NODES)
    result = rank_suspects([_suspect("high_central", 0.9)], path)
    d = result[0].to_dict()
    # 4 decimal places max
    assert len(str(d["combined_score"]).split(".")[-1]) <= 4
