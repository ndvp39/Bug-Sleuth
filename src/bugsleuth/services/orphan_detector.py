"""Detect orphan and weakly-connected components in a code graph.

Extension Task F/B: identifies modules with no inbound edges (orphans),
isolated clusters (weakly connected components of size 1), and
dangling bridges (articulation points with only one connected community).
Generates an orphan report as a markdown string.
"""

from __future__ import annotations

import json
from pathlib import Path

import networkx as nx


def _load_graph(graph_json_path: str) -> tuple[nx.DiGraph, dict]:
    raw = json.loads(Path(graph_json_path).read_text(encoding="utf-8"))
    g = nx.DiGraph()
    for node in raw["nodes"]:
        g.add_node(node["id"], **node)
    for edge in raw.get("edges", []):
        g.add_edge(edge["source"], edge["target"],
                   label=edge.get("label", ""),
                   edge_type=edge.get("edge_type", "EXTRACTED"))
    return g, raw


def detect_orphans(graph_json_path: str) -> dict:
    """Analyse graph for orphans, singletons, and dangling bridges.

    Returns a dict with keys:
      no_inbound   — module nodes with zero inbound edges
      no_outbound  — module nodes with zero outbound edges
      singletons   — nodes in weakly-connected components of size 1
      dangling_bridges — bridge nodes connecting to only one other community
    """
    g, raw = _load_graph(graph_json_path)
    node_meta = {n["id"]: n for n in raw["nodes"]}

    module_nodes = [nid for nid, d in g.nodes(data=True)
                    if d.get("type") == "module"]

    no_inbound = [nid for nid in module_nodes if g.in_degree(nid) == 0]
    no_outbound = [nid for nid in module_nodes if g.out_degree(nid) == 0]

    undirected = g.to_undirected()
    singletons = [
        list(comp)[0]
        for comp in nx.connected_components(undirected)
        if len(comp) == 1
    ]

    bridges = raw.get("analysis", {}).get("bridges", [])
    community_map = {n["id"]: n.get("community") for n in raw["nodes"]}
    dangling_bridges = []
    for bridge_id in bridges:
        if bridge_id not in g:
            continue
        neighbours = set(g.predecessors(bridge_id)) | set(g.successors(bridge_id))
        neighbour_communities = {
            community_map.get(n) for n in neighbours
            if community_map.get(n) is not None
        }
        own_community = community_map.get(bridge_id)
        external = neighbour_communities - {own_community}
        if len(external) <= 1:
            dangling_bridges.append(bridge_id)

    return {
        "no_inbound": sorted(no_inbound),
        "no_outbound": sorted(no_outbound),
        "singletons": sorted(singletons),
        "dangling_bridges": sorted(dangling_bridges),
    }


def generate_orphan_report(graph_json_path: str, output_path: str | None = None) -> str:
    """Generate a markdown orphan-detection report; optionally write to file."""
    findings = detect_orphans(graph_json_path)

    lines = [
        "# Orphan Component Detection Report",
        "## Task F/B Extension — BugSleuth Reverse Engineering",
        "",
        "Orphan detection identifies structurally isolated or weakly-connected",
        "components that may indicate dead code, missing tests, or under-documented",
        "subsystems.",
        "",
        "---",
        "",
        "## Modules with No Inbound Edges",
        "",
        "These modules are never imported by any other module in the codebase.",
        "Candidates for: entry points, dead code, or missing integration.",
        "",
    ]
    if findings["no_inbound"]:
        for nid in findings["no_inbound"]:
            lines.append(f"- `{nid}`")
    else:
        lines.append("*(none found)*")

    lines += [
        "",
        "## Modules with No Outbound Edges",
        "",
        "These modules import nothing from within the codebase.",
        "Candidates for: pure data files, constants-only modules, or stubs.",
        "",
    ]
    if findings["no_outbound"]:
        for nid in findings["no_outbound"]:
            lines.append(f"- `{nid}`")
    else:
        lines.append("*(none found)*")

    lines += [
        "",
        "## Singleton Nodes (Isolated Components)",
        "",
        "Nodes with no edges to any other node in the undirected graph.",
        "Candidates for: truly standalone scripts or incorrectly parsed files.",
        "",
    ]
    if findings["singletons"]:
        for nid in findings["singletons"]:
            lines.append(f"- `{nid}`")
    else:
        lines.append("*(none found)*")

    lines += [
        "",
        "## Dangling Bridges",
        "",
        "Bridge (articulation) nodes whose removal would disconnect a cluster",
        "that connects to only one external community. These are single-seam",
        "extension points — the most common location for interface-mismatch bugs.",
        "",
    ]
    if findings["dangling_bridges"]:
        for nid in findings["dangling_bridges"]:
            lines.append(f"- `{nid}`")
    else:
        lines.append("*(none found)*")

    lines += [
        "",
        "---",
        "",
        "**Generated by `orphan_detector.py` (Task F/B extension)**",
    ]

    content = "\n".join(lines)
    if output_path:
        Path(output_path).write_text(content, encoding="utf-8")
    return content
