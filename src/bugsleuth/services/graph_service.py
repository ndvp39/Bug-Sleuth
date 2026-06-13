"""Orchestrates the Grphify-equivalent pipeline: scan → analyze → export.

Also exposes a ``load()`` classmethod for parsing an existing graph.json
back into a ``GraphData`` instance with full query capabilities.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from bugsleuth.services.graph_analyzer import GraphAnalyzer
from bugsleuth.services.graph_builder import CodeScanner
from bugsleuth.services.graph_exporter import GraphExporter
from bugsleuth.services.graph_models import GraphData, GraphNode

logger = logging.getLogger(__name__)


class GraphService:
    """Entry point for graph generation: produces graph.json, graph.html, GRAPHREPORT.md.

    Implements the three-layer pipeline described in PLAN.md:
    Files → Grphify (this service) → Obsidian.
    """

    def __init__(self, target_dir: str, output_dir: str) -> None:
        """Initialize with the target codebase path and the output directory."""
        self._target_dir = target_dir
        self._output_dir = output_dir

    def run(self) -> dict[str, str]:
        """Execute the full pipeline; return a dict of artifact name → file path."""
        logger.info("Scanning %s ...", self._target_dir)
        nodes, edges = CodeScanner(self._target_dir).scan()
        logger.info("Found %d nodes, %d edges.", len(nodes), len(edges))

        data = GraphData(
            target_dir=self._target_dir,
            nodes=nodes,
            edges=edges,
        )

        logger.info("Analyzing graph ...")
        data = GraphAnalyzer(data).analyze()
        logger.info(
            "Analysis: %d communities, %d hubs, %d bridges, %d god nodes.",
            len(data.communities), len(data.hubs),
            len(data.bridges), len(data.god_nodes),
        )

        logger.info("Exporting to %s ...", self._output_dir)
        paths = GraphExporter(data, self._output_dir).export_all()
        logger.info("Done: %s", list(paths.values()))
        return paths

    # ── read-back API ─────────────────────────────────────────────────────────

    @classmethod
    def load(cls, graph_json_path: str) -> GraphData:
        """Parse an existing graph.json into a fully-populated GraphData."""
        raw = json.loads(Path(graph_json_path).read_text(encoding="utf-8"))
        return GraphData.from_dict(raw)

    @classmethod
    def hubs(cls, graph_json_path: str) -> list[GraphNode]:
        """Return hub nodes from a saved graph.json."""
        data = cls.load(graph_json_path)
        return [data.nodes[nid] for nid in data.hubs if nid in data.nodes]

    @classmethod
    def bridges(cls, graph_json_path: str) -> list[GraphNode]:
        """Return bridge (articulation-point) nodes from a saved graph.json."""
        data = cls.load(graph_json_path)
        return [data.nodes[nid] for nid in data.bridges if nid in data.nodes]

    @classmethod
    def god_nodes(cls, graph_json_path: str) -> list[GraphNode]:
        """Return God Nodes from a saved graph.json."""
        data = cls.load(graph_json_path)
        return [data.nodes[nid] for nid in data.god_nodes if nid in data.nodes]

    @classmethod
    def nodes_in_community(cls, graph_json_path: str, community_id: int) -> list[GraphNode]:
        """Return all nodes belonging to a given community."""
        data = cls.load(graph_json_path)
        return [n for n in data.nodes.values() if n.community == community_id]
