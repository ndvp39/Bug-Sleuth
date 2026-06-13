"""Orchestrates the Grphify-equivalent pipeline: scan → analyze → export."""

from __future__ import annotations

import logging

from bugsleuth.services.graph_analyzer import GraphAnalyzer
from bugsleuth.services.graph_builder import CodeScanner
from bugsleuth.services.graph_exporter import GraphExporter
from bugsleuth.services.graph_models import GraphData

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
