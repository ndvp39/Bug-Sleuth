"""Rank LLM suspect nodes by combining confidence with graph centrality.

Extension Task F/C: after the Analyst returns suspects with LLM confidence
scores, this service augments each node with betweenness centrality, bridge,
hub, and God Node flags from graph.json and computes a combined_score.

Combined score formula:
  combined_score = confidence * (1 + 10*centrality + 0.2*bridge + 0.1*hub + 0.15*god)

Graph-important nodes (bridges, hubs) are amplified without overriding the
LLM's judgement — a zero-confidence node stays zero regardless of centrality.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from bugsleuth.agents.agent_analyst import SuspectNode

_CENTRALITY_SCALE = 10.0
_BRIDGE_WEIGHT = 0.20
_HUB_WEIGHT = 0.10
_GOD_WEIGHT = 0.15


@dataclass
class RankedSuspect:
    node_id: str
    file_path: str
    line_number: int | None
    confidence: float
    centrality: float
    is_bridge: bool
    is_hub: bool
    is_god_node: bool
    combined_score: float
    reasoning: str

    def to_dict(self) -> dict:
        return {
            "node_id": self.node_id,
            "file_path": self.file_path,
            "line_number": self.line_number,
            "confidence": self.confidence,
            "centrality": self.centrality,
            "is_bridge": self.is_bridge,
            "is_hub": self.is_hub,
            "is_god_node": self.is_god_node,
            "combined_score": round(self.combined_score, 4),
            "reasoning": self.reasoning,
        }


def _load_node_index(graph_json_path: str) -> dict[str, dict]:
    """Return node_id -> node dict from graph.json."""
    data = json.loads(Path(graph_json_path).read_text(encoding="utf-8"))
    return {n["id"]: n for n in data["nodes"]}


def _compute_score(
    confidence: float,
    centrality: float,
    is_bridge: bool,
    is_hub: bool,
    is_god_node: bool,
) -> float:
    multiplier = (
        1.0
        + _CENTRALITY_SCALE * centrality
        + _BRIDGE_WEIGHT * int(is_bridge)
        + _HUB_WEIGHT * int(is_hub)
        + _GOD_WEIGHT * int(is_god_node)
    )
    return confidence * multiplier


def rank_suspects(
    suspects: list[SuspectNode],
    graph_json_path: str,
) -> list[RankedSuspect]:
    """Augment suspects with graph metrics and return sorted by combined_score desc."""
    node_index = _load_node_index(graph_json_path)
    ranked: list[RankedSuspect] = []
    for s in suspects:
        g = node_index.get(s.node_id, {})
        centrality = g.get("betweenness_centrality", 0.0)
        is_bridge = bool(g.get("is_bridge", False))
        is_hub = bool(g.get("is_hub", False))
        is_god_node = bool(g.get("is_god_node", False))
        score = _compute_score(s.confidence, centrality, is_bridge, is_hub, is_god_node)
        ranked.append(RankedSuspect(
            node_id=s.node_id,
            file_path=s.file_path,
            line_number=s.line_number,
            confidence=s.confidence,
            centrality=centrality,
            is_bridge=is_bridge,
            is_hub=is_hub,
            is_god_node=is_god_node,
            combined_score=score,
            reasoning=s.reasoning,
        ))
    return sorted(ranked, key=lambda r: r.combined_score, reverse=True)
