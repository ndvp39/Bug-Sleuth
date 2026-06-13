"""Unit tests for orphan_detector (Task F/B extension)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bugsleuth.services.orphan_detector import (
    detect_orphans,
    generate_orphan_report,
)


def _graph(tmp_path: Path, nodes: list, edges: list | None = None) -> str:
    data = {
        "nodes": nodes,
        "edges": edges or [],
        "analysis": {
            "hubs": [],
            "bridges": [n["id"] for n in nodes if n.get("is_bridge")],
            "god_nodes": [],
        },
    }
    p = tmp_path / "graph.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return str(p)


_NODES = [
    {"id": "std", "type": "module", "community": 1,
     "betweenness_centrality": 0.01, "is_bridge": False},
    {"id": "contrib", "type": "module", "community": 10,
     "betweenness_centrality": 0.0, "is_bridge": True},
    {"id": "tests.tests_contrib", "type": "module", "community": 17,
     "betweenness_centrality": 0.0, "is_bridge": False},
]
_EDGES = [
    {"source": "contrib", "target": "std", "label": "imports", "edge_type": "EXTRACTED"},
    {"source": "tests.tests_contrib", "target": "contrib",
     "label": "imports", "edge_type": "EXTRACTED"},
]


def test_detect_orphans_returns_dict(tmp_path):
    path = _graph(tmp_path, _NODES, _EDGES)
    result = detect_orphans(path)
    assert isinstance(result, dict)
    for key in ("no_inbound", "no_outbound", "singletons", "dangling_bridges"):
        assert key in result


def test_no_inbound_detects_entry_points(tmp_path):
    path = _graph(tmp_path, _NODES, _EDGES)
    result = detect_orphans(path)
    # std has inbound from contrib; tests_contrib has inbound from nothing
    # contrib has inbound from tests_contrib
    assert "tests.tests_contrib" in result["no_inbound"]


def test_no_outbound_detects_leaves(tmp_path):
    # std has no outbound edges in our edge list
    path = _graph(tmp_path, _NODES, _EDGES)
    result = detect_orphans(path)
    assert "std" in result["no_outbound"]


def test_singletons_empty_when_all_connected(tmp_path):
    path = _graph(tmp_path, _NODES, _EDGES)
    result = detect_orphans(path)
    assert result["singletons"] == []


def test_singletons_detected_for_isolated_node(tmp_path):
    isolated = [{"id": "solo", "type": "module", "community": 99,
                 "betweenness_centrality": 0.0, "is_bridge": False}]
    path = _graph(tmp_path, isolated, [])
    result = detect_orphans(path)
    assert "solo" in result["singletons"]


def test_no_outbound_empty_when_all_have_edges(tmp_path):
    nodes = [
        {"id": "a", "type": "module", "community": 0,
         "betweenness_centrality": 0.0, "is_bridge": False},
        {"id": "b", "type": "module", "community": 0,
         "betweenness_centrality": 0.0, "is_bridge": False},
    ]
    edges = [
        {"source": "a", "target": "b", "label": "", "edge_type": "EXTRACTED"},
        {"source": "b", "target": "a", "label": "", "edge_type": "EXTRACTED"},
    ]
    path = _graph(tmp_path, nodes, edges)
    result = detect_orphans(path)
    assert result["no_outbound"] == []


def test_generate_orphan_report_returns_string(tmp_path):
    path = _graph(tmp_path, _NODES, _EDGES)
    report = generate_orphan_report(path)
    assert isinstance(report, str)
    assert "## Modules with No Inbound Edges" in report


def test_generate_orphan_report_writes_file(tmp_path):
    path = _graph(tmp_path, _NODES, _EDGES)
    out = str(tmp_path / "orphan_report.md")
    generate_orphan_report(path, out)
    assert Path(out).exists()
    content = Path(out).read_text(encoding="utf-8")
    assert "Orphan Component Detection" in content


def test_generate_orphan_report_mentions_none_found_for_singletons(tmp_path):
    path = _graph(tmp_path, _NODES, _EDGES)
    report = generate_orphan_report(path)
    assert "*(none found)*" in report
