"""Pure helper functions for run_analysis.py — no I/O, no side effects."""

from __future__ import annotations

import json
import re
from pathlib import Path


def load_graph(path: str) -> dict:
    """Load and return graph.json as a dict."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def nodes_in(graph: dict, communities: list[int]) -> list[dict]:
    """Return all nodes whose community is in the given list."""
    return [n for n in graph["nodes"] if n.get("community") in communities]


def test_to_impl_name(test_id: str) -> str | None:
    """Extract the function name under test from a test node id."""
    m = re.search(r"test_(\w+)", test_id)
    return m.group(1) if m else None


def score_node(node: dict, test_names: set[str], bridge_modules: set[str]) -> float:
    """Score a function node by graph signals (no LLM)."""
    nid: str = node["id"]
    score = 0.0

    if node.get("is_bridge"):
        score += 0.30

    parts = nid.rsplit(".", 1)
    if len(parts) == 2 and parts[0] in bridge_modules:
        score += 0.25

    label: str = node.get("label", "")
    matches = sum(
        1 for t in test_names
        if label == t or label.startswith(t) or label.endswith(t)
    )
    score += 0.30 * matches
    score += min(node.get("betweenness_centrality", 0.0) * 20, 0.10)
    return round(score, 4)
