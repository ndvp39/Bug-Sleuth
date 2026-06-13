"""Unit tests for GraphAnalyzer."""

from bugsleuth.constants import EDGE_EXTRACTED
from bugsleuth.services.graph_analyzer import GraphAnalyzer, _percentile_threshold
from bugsleuth.services.graph_models import GraphData, GraphEdge, GraphNode


def _make_node(nid: str) -> GraphNode:
    return GraphNode(id=nid, label=nid, node_type="function", file="f.py", line=1)


def _make_linear_data() -> GraphData:
    """a → b → c → d (linear chain)."""
    data = GraphData(target_dir="/fake")
    for nid in ["a", "b", "c", "d"]:
        data.nodes[nid] = _make_node(nid)
    data.edges = [
        GraphEdge("a", "b", EDGE_EXTRACTED, "defines"),
        GraphEdge("b", "c", EDGE_EXTRACTED, "defines"),
        GraphEdge("c", "d", EDGE_EXTRACTED, "defines"),
    ]
    return data


def test_analyze_returns_same_data_object() -> None:
    data = _make_linear_data()
    result = GraphAnalyzer(data).analyze()
    assert result is data


def test_analyze_assigns_communities() -> None:
    data = _make_linear_data()
    GraphAnalyzer(data).analyze()
    assert len(data.communities) > 0


def test_analyze_every_node_gets_community() -> None:
    data = _make_linear_data()
    GraphAnalyzer(data).analyze()
    assert all(n.community is not None for n in data.nodes.values())


def test_analyze_calculates_nonzero_centrality() -> None:
    data = _make_linear_data()
    GraphAnalyzer(data).analyze()
    assert any(n.betweenness_centrality > 0 for n in data.nodes.values())


def test_analyze_identifies_hubs() -> None:
    data = _make_linear_data()
    GraphAnalyzer(data).analyze()
    assert isinstance(data.hubs, list)


def test_analyze_identifies_bridges() -> None:
    data = _make_linear_data()
    GraphAnalyzer(data).analyze()
    assert isinstance(data.bridges, list)


def test_analyze_empty_graph_does_not_crash() -> None:
    data = GraphData(target_dir="/empty")
    result = GraphAnalyzer(data).analyze()
    assert result.communities == []
    assert result.hubs == []
    assert result.bridges == []
    assert result.god_nodes == []


def test_analyze_no_edges_graph() -> None:
    data = GraphData(target_dir="/noedges")
    for nid in ["x", "y"]:
        data.nodes[nid] = _make_node(nid)
    GraphAnalyzer(data).analyze()
    # Each node is its own community when there are no edges
    assert len(data.communities) == 2


def test_percentile_threshold_empty() -> None:
    assert _percentile_threshold([], 80) == 0.0


def test_percentile_threshold_single() -> None:
    assert _percentile_threshold([5.0], 80) == 5.0


def test_percentile_threshold_values() -> None:
    vals = [1.0, 2.0, 3.0, 4.0, 5.0]
    result = _percentile_threshold(vals, 80)
    assert result >= 4.0
