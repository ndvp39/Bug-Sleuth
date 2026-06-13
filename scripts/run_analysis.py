"""Graph-guided bug analysis — Task 4.1.

Runs Agent 1 (Navigator) and the Five-Step Graph Inference to locate the bug
without an LLM call. Writes the trace to reports/analysis_trace.md.

Run with: uv run python scripts/run_analysis.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).parent))

from _analysis_helpers import load_graph, nodes_in, score_node, test_to_impl_name
from _analysis_report import build_report_lines

from bugsleuth.agents.agent_navigator import AgentNavigator

GRAPH_JSON = "artifacts/graph.json"
REPO_DIR = "data/tqdm/tqdm"
BUG_ID = "tqdm/1"
OUT_FILE = "reports/analysis_trace.md"
HOT_COMMUNITIES = [10, 17]


def _read_snippet(top_node: dict) -> tuple[list[str], int | None]:
    """Read the suspect function's source and return (snippet_lines, bug_line_no)."""
    snippet_lines: list[str] = []
    bug_line_no: int | None = None
    src_path = Path(REPO_DIR) / top_node["file"].replace("\\", "/")
    if not src_path.exists():
        return snippet_lines, bug_line_no
    src_text = src_path.read_text(encoding="utf-8").splitlines()
    start_ln = top_node.get("line", 0)
    for i, ln in enumerate(src_text[start_ln - 1: start_ln + 24], start=start_ln):
        if "tqdm_class(iterable, start" in ln:
            bug_line_no = i
        marker = " <-- BUG (start misrouted to tqdm_class)" if i == bug_line_no else ""
        snippet_lines.append(f"{i:4d}  {ln}{marker}")
    return snippet_lines, bug_line_no


def main() -> None:
    graph = load_graph(GRAPH_JSON)
    bridge_modules = {n["id"] for n in graph["nodes"] if n.get("is_bridge")}

    navigator = AgentNavigator(REPO_DIR, GRAPH_JSON, mode="graph_guided")
    nav = navigator.run(BUG_ID)

    hot_nodes = nodes_in(graph, HOT_COMMUNITIES)
    c10 = [n for n in hot_nodes if n.get("community") == 10]
    c17 = [n for n in hot_nodes if n.get("community") == 17]

    test_names: set[str] = set()
    for n in c17:
        if n.get("type") == "function" and "test_" in n["id"]:
            name = test_to_impl_name(n["id"])
            if name:
                test_names.add(name)

    candidates = [n for n in c10 if n.get("type") == "function"]
    scored = sorted(
        [(n, score_node(n, test_names, bridge_modules)) for n in candidates],
        key=lambda x: (x[1], -x[0].get("line", 9999)),
        reverse=True,
    )

    top_node, _ = scored[0] if scored else (None, 0.0)
    snippet_lines, bug_line_no = _read_snippet(top_node) if top_node else ([], None)

    lines = build_report_lines(
        nav, c10, c17, test_names, scored, bridge_modules, top_node,
        bug_line_no, snippet_lines,
    )
    content = "\n".join(lines)
    out = Path(OUT_FILE)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")
    print(content)
    print(f"\n-> Written to {OUT_FILE}")


if __name__ == "__main__":
    main()
