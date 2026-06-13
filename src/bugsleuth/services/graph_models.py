"""Data models for the Grphify-equivalent graph representation."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class GraphNode:
    """A code-entity node: module, class, or function."""

    id: str
    label: str
    node_type: str          # "module" | "class" | "function"
    file: str
    line: int
    community: int | None = None
    betweenness_centrality: float = 0.0
    is_hub: bool = False
    is_bridge: bool = False
    is_god_node: bool = False

    def to_dict(self) -> dict:
        """Serialize to a plain dict for JSON export."""
        return {
            "id": self.id,
            "label": self.label,
            "type": self.node_type,
            "file": self.file,
            "line": self.line,
            "community": self.community,
            "betweenness_centrality": round(self.betweenness_centrality, 4),
            "is_hub": self.is_hub,
            "is_bridge": self.is_bridge,
            "is_god_node": self.is_god_node,
        }


@dataclass
class GraphEdge:
    """A directed relationship between two code entities."""

    source: str
    target: str
    edge_type: str          # EXTRACTED | INFERRED | AMBIGUOUS
    label: str
    confidence: float = 1.0

    def to_dict(self) -> dict:
        """Serialize to a plain dict for JSON export."""
        return {
            "source": self.source,
            "target": self.target,
            "type": self.edge_type,
            "label": self.label,
            "confidence": self.confidence,
        }


@dataclass
class GraphData:
    """Container for the complete graph and all analysis results."""

    target_dir: str = ""
    nodes: dict[str, GraphNode] = field(default_factory=dict)
    edges: list[GraphEdge] = field(default_factory=list)
    communities: list[list[str]] = field(default_factory=list)
    hubs: list[str] = field(default_factory=list)
    bridges: list[str] = field(default_factory=list)
    god_nodes: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "GraphData":
        """Deserialise a graph.json dict back into a GraphData instance."""
        meta = data.get("metadata", {})
        nodes: dict[str, GraphNode] = {}
        for n in data.get("nodes", []):
            node = GraphNode(
                id=n["id"],
                label=n.get("label", n["id"]),
                node_type=n.get("type", "module"),
                file=n.get("file", ""),
                line=n.get("line", 0),
                community=n.get("community"),
                betweenness_centrality=n.get("betweenness_centrality", 0.0),
                is_hub=n.get("is_hub", False),
                is_bridge=n.get("is_bridge", False),
                is_god_node=n.get("is_god_node", False),
            )
            nodes[node.id] = node
        edges = [
            GraphEdge(
                source=e["source"],
                target=e["target"],
                edge_type=e.get("type", e.get("edge_type", "EXTRACTED")),
                label=e.get("label", ""),
                confidence=e.get("confidence", 1.0),
            )
            for e in data.get("edges", [])
        ]
        analysis = data.get("analysis", {})
        communities_raw = data.get("communities", [])
        return cls(
            target_dir=meta.get("target_dir", ""),
            nodes=nodes,
            edges=edges,
            communities=communities_raw,
            hubs=analysis.get("hubs", []),
            bridges=analysis.get("bridges", []),
            god_nodes=analysis.get("god_nodes", []),
        )
