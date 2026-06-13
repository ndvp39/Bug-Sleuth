"""Analyzes a code graph: communities, centrality, hubs, bridges, God Nodes."""

from __future__ import annotations

import networkx as nx

from bugsleuth.services.graph_models import GraphData


def _percentile_threshold(values: list[float], pct: float) -> float:
    """Return the value at the given percentile (0–100) without numpy."""
    if not values:
        return 0.0
    sorted_vals = sorted(values)
    idx = max(0, int(len(sorted_vals) * pct / 100) - 1)
    return sorted_vals[idx]


class GraphAnalyzer:
    """Enriches GraphData with community detection and centrality metrics."""

    # Nodes in the top N% of betweenness centrality are marked as hubs.
    _HUB_PERCENTILE = 80
    # Nodes in the top N% of BOTH out-degree and centrality are God Nodes.
    _GOD_NODE_PERCENTILE = 80

    def __init__(self, data: GraphData) -> None:
        """Initialize with a populated GraphData (nodes + edges present)."""
        self._data = data
        self._graph: nx.DiGraph = nx.DiGraph()

    def analyze(self) -> GraphData:
        """Run the full analysis pipeline; return the enriched GraphData."""
        self._build_nx_graph()
        self._detect_communities()
        self._calculate_centrality()
        self._identify_hubs()
        self._identify_bridges()
        self._identify_god_nodes()
        return self._data

    def _build_nx_graph(self) -> None:
        self._graph.add_nodes_from(self._data.nodes.keys())
        for edge in self._data.edges:
            if edge.source in self._data.nodes and edge.target in self._data.nodes:
                self._graph.add_edge(
                    edge.source, edge.target,
                    label=edge.label, edge_type=edge.edge_type,
                )

    def _detect_communities(self) -> None:
        undirected = self._graph.to_undirected()
        if undirected.number_of_edges() == 0:
            self._data.communities = [[nid] for nid in self._data.nodes]
            for i, nid in enumerate(self._data.nodes):
                self._data.nodes[nid].community = i
            return
        raw = nx.algorithms.community.greedy_modularity_communities(undirected)
        self._data.communities = [sorted(c) for c in raw]
        community_map: dict[str, int] = {}
        for idx, community in enumerate(self._data.communities):
            for nid in community:
                community_map[nid] = idx
        for nid, node in self._data.nodes.items():
            node.community = community_map.get(nid)

    def _calculate_centrality(self) -> None:
        centrality = nx.betweenness_centrality(self._graph)
        for nid, score in centrality.items():
            if nid in self._data.nodes:
                self._data.nodes[nid].betweenness_centrality = score

    def _identify_hubs(self) -> None:
        scores = [n.betweenness_centrality for n in self._data.nodes.values()]
        threshold = _percentile_threshold(scores, self._HUB_PERCENTILE)
        hubs = [
            nid for nid, n in self._data.nodes.items()
            if n.betweenness_centrality >= threshold and threshold > 0
        ]
        for nid in hubs:
            self._data.nodes[nid].is_hub = True
        self._data.hubs = hubs

    def _identify_bridges(self) -> None:
        undirected = self._graph.to_undirected()
        art_points = list(nx.articulation_points(undirected))
        for nid in art_points:
            if nid in self._data.nodes:
                self._data.nodes[nid].is_bridge = True
        self._data.bridges = [p for p in art_points if p in self._data.nodes]

    def _identify_god_nodes(self) -> None:
        cent_vals = [n.betweenness_centrality for n in self._data.nodes.values()]
        cent_thresh = _percentile_threshold(cent_vals, self._GOD_NODE_PERCENTILE)
        out_degrees = dict(self._graph.out_degree())
        deg_thresh = _percentile_threshold(
            [float(d) for d in out_degrees.values()], self._GOD_NODE_PERCENTILE
        )
        god_nodes = [
            nid for nid, node in self._data.nodes.items()
            if (node.betweenness_centrality >= cent_thresh
                and out_degrees.get(nid, 0) >= deg_thresh
                and cent_thresh > 0 and deg_thresh > 0)
        ]
        for nid in god_nodes:
            self._data.nodes[nid].is_god_node = True
        self._data.god_nodes = god_nodes
