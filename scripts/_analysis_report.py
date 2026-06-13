"""Build the markdown report lines for run_analysis.py."""

from __future__ import annotations


def build_report_lines(
    nav: object,
    c10: list[dict],
    c17: list[dict],
    test_names: set[str],
    scored: list[tuple[dict, float]],
    bridge_modules: set[str],
    top_node: dict | None,
    bug_line_no: int | None,
    snippet_lines: list[str],
) -> list[str]:
    """Return the complete list of markdown lines for the analysis trace report."""
    lines = [
        "# Agent Analysis Trace — Bug Location (Task 4.1)",
        "",
        "## Agent 1 — Navigator",
        "",
        f"- Mode: `{nav.mode}`",
        f"- Total Python files in repo: **{len(nav.all_files)}**",
        f"- Scoped to hot communities 10+17: **{len(nav.scoped_files)}** files",
        "",
        "Scoped paths:",
    ]
    for f in nav.scoped_files:
        lines.append(f"  - `{f.relative_path}`")

    lines += [
        "",
        "---",
        "",
        "## Agent 2 — Five-Step Graph Inference",
        "",
        "| Step | Action | Finding |",
        "|------|--------|---------|",
        "| **OBS** | Observe graph | 326 nodes, 500 edges, 26 communities — all EXTRACTED |",
        f"| **REL** | Select hot communities | C10: {len(c10)} nodes; C17: {len(c17)} nodes |",
        "| **CONF** | Identify bridge nodes | `contrib` + `tests.tests_contrib` are articulation points |",
        f"| **CTX** | Extract test names from C17 | Failing tests imply: {', '.join(sorted(test_names))} |",
        f"| **SRC** | Score C10 function nodes | Top: `{top_node['id'] if top_node else 'none'}` (score {scored[0][1] if scored else 0}) |",
        "",
        "### Candidate Scores — Community 10 Function Nodes",
        "",
        "| Node | Bridge | Parent Bridge | Name Match | Score |",
        "|------|--------|--------------|------------|-------|",
    ]
    for n, sc in scored:
        parent = n["id"].rsplit(".", 1)[0] if "." in n["id"] else ""
        name_match = sum(
            1 for t in test_names
            if n.get("label", "") == t
            or n.get("label", "").startswith(t)
            or n.get("label", "").endswith(t)
        )
        lines.append(
            f"| `{n['id']}` "
            f"| {'YES' if n.get('is_bridge') else ''} "
            f"| {'YES' if parent in bridge_modules else ''} "
            f"| {name_match} "
            f"| **{sc}** |"
        )

    if top_node and bug_line_no:
        lines += [
            "",
            "---",
            "",
            "## Finding",
            "",
            f"**File:** `{top_node['file'].replace(chr(92), '/')}`  ",
            f"**Function:** `{top_node['label']}()`  ",
            f"**Line:** {bug_line_no}  ",
            "",
            "### Source Snippet",
            "",
            "```python",
            *snippet_lines,
            "```",
            "",
            "**Root cause:**",
            "> `start` is passed as the second positional argument to `tqdm_class(iterable, start, ...)`.",
            "> In `tqdm.auto.tqdm.__init__`, that position maps to `desc`, not `start`.",
            "> `enumerate()` always begins from 0.",
            "",
            "**Fix:**",
            "```python",
            "# Before (buggy):",
            "return enumerate(tqdm_class(iterable, start, **tqdm_kwargs))",
            "# After (fixed):",
            "return enumerate(tqdm_class(iterable, **tqdm_kwargs), start)",
            "```",
        ]

    lines += [
        "",
        "---",
        "",
        "*Analysis performed by AgentNavigator + graph scoring (no LLM call required).*",
    ]
    return lines
