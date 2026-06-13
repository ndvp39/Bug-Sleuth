"""Exports GraphData to graph.json, graph.html, and GRAPHREPORT.md."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from pyvis.network import Network

from bugsleuth.constants import EDGE_AMBIGUOUS, EDGE_EXTRACTED, EDGE_INFERRED
from bugsleuth.services.graph_models import GraphData

_NODE_COLORS = {"module": "#4A90D9", "class": "#F5A623", "function": "#7ED321"}
_EDGE_COLORS = {
    EDGE_EXTRACTED: "#555555",
    EDGE_INFERRED: "#FF9900",
    EDGE_AMBIGUOUS: "#FF0000",
}
_GOD_NODE_COLOR = "#D0021B"
_HUB_COLOR = "#9013FE"
_BRIDGE_COLOR = "#00C853"


class GraphExporter:
    """Writes graph.json, graph.html, and GRAPHREPORT.md from a GraphData."""

    def __init__(self, data: GraphData, output_dir: str) -> None:
        """Initialize with analyzed GraphData and the output directory path."""
        self._data = data
        self._out = Path(output_dir)
        self._out.mkdir(parents=True, exist_ok=True)

    def export_all(self) -> dict[str, str]:
        """Export all three artifacts; return a dict of artifact → file path."""
        return {
            "graph_json": self.export_json(),
            "graph_html": self.export_html(),
            "report_md": self.export_report(),
        }

    def export_json(self) -> str:
        """Serialize GraphData to graph.json and return the file path."""
        d = self._data
        edge_counts = {EDGE_EXTRACTED: 0, EDGE_INFERRED: 0, EDGE_AMBIGUOUS: 0}
        for e in d.edges:
            edge_counts[e.edge_type] = edge_counts.get(e.edge_type, 0) + 1
        payload = {
            "version": "1.00",
            "metadata": {
                "target_dir": d.target_dir,
                "generated_at": datetime.now(timezone.utc).isoformat(),
                "node_count": len(d.nodes),
                "edge_count": len(d.edges),
                "community_count": len(d.communities),
                "edge_types": edge_counts,
            },
            "nodes": [n.to_dict() for n in d.nodes.values()],
            "edges": [e.to_dict() for e in d.edges],
            "communities": [
                {"id": i, "nodes": c} for i, c in enumerate(d.communities)
            ],
            "analysis": {
                "hubs": d.hubs,
                "bridges": d.bridges,
                "god_nodes": d.god_nodes,
            },
        }
        path = self._out / "graph.json"
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return str(path)

    def export_html(self) -> str:
        """Build an interactive pyvis graph and write graph.html."""
        net = Network(directed=True, height="750px", width="100%", notebook=False)
        for nid, node in self._data.nodes.items():
            if node.is_god_node:
                color = _GOD_NODE_COLOR
            elif node.is_hub:
                color = _HUB_COLOR
            elif node.is_bridge:
                color = _BRIDGE_COLOR
            else:
                color = _NODE_COLORS.get(node.node_type, "#999999")
            net.add_node(
                nid, label=node.label, color=color,
                group=node.community or 0,
                title=f"{node.node_type}: {node.file}:{node.line}",
            )
        for edge in self._data.edges:
            if edge.source in self._data.nodes and edge.target in self._data.nodes:
                net.add_edge(
                    edge.source, edge.target,
                    title=edge.label,
                    color=_EDGE_COLORS.get(edge.edge_type, "#555555"),
                )
        path = self._out / "graph.html"
        path.write_text(net.generate_html(), encoding="utf-8")
        return str(path)

    def export_report(self) -> str:
        """Generate GRAPHREPORT.md summarising communities and key nodes."""
        d = self._data
        edge_counts = {EDGE_EXTRACTED: 0, EDGE_INFERRED: 0, EDGE_AMBIGUOUS: 0}
        for e in d.edges:
            edge_counts[e.edge_type] = edge_counts.get(e.edge_type, 0) + 1
        hub_lines = [f"- `{h}`" for h in d.hubs] or ["- None"]
        bridge_lines = [f"- `{b}`" for b in d.bridges] or ["- None"]
        god_lines = [f"- `{g}`" for g in d.god_nodes] or ["- None"]
        lines: list[str] = [
            "# GRAPHREPORT",
            f"**Target:** `{d.target_dir}`  ",
            f"**Generated:** {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            "", "## Summary",
            "| Metric | Value |", "|---|---|",
            f"| Nodes | {len(d.nodes)} |",
            f"| Edges | {len(d.edges)} |",
            f"| Communities | {len(d.communities)} |",
            f"| EXTRACTED edges | {edge_counts[EDGE_EXTRACTED]} |",
            f"| INFERRED edges | {edge_counts[EDGE_INFERRED]} |",
            f"| AMBIGUOUS edges | {edge_counts[EDGE_AMBIGUOUS]} |",
            "", "## Hub Nodes (high betweenness centrality)",
            *hub_lines,
            "", "## Bridge Nodes (articulation points)",
            *bridge_lines,
            "", "## God Nodes (high out-degree + high centrality)",
            *god_lines,
            "", "## Communities",
        ]
        for i, community in enumerate(d.communities):
            lines += [f"### Community {i} ({len(community)} nodes)"]
            lines += [f"- `{n}`" for n in community[:10]]
            if len(community) > 10:
                lines.append("- *(more...)*")
            lines.append("")
        path = self._out / "GRAPHREPORT.md"
        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
