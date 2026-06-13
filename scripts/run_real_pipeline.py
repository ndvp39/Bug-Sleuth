"""Run the real three-agent pipeline with live Anthropic API calls.

Demonstrates tasks 4.1 (Agent 2 locates bug) and 4.3 (Agent 3 proposes fix)
using the real LLM. Results printed to stdout and saved to
reports/real_pipeline_output.md.
"""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from bugsleuth.sdk.sdk import BugSleuthSDK  # noqa: E402

OUT_FILE = "reports/real_pipeline_output.md"


def main() -> None:
    sdk = BugSleuthSDK()

    print("=" * 60)
    print("BugSleuth — Real Agent Pipeline (graph_guided mode)")
    print("=" * 60)

    # ── Agent 1: Navigator ───────────────────────────────────────
    print("\n[Agent 1] Navigator running...")
    nav = sdk.run_navigator("graph_guided")
    nav_d = nav.to_dict()
    print(f"  Total files : {nav_d['total_files']}")
    print(f"  Scoped files: {nav_d['scoped_files']}")
    for p in nav_d["scoped_paths"]:
        print(f"    - {p}")

    # ── Agent 2: Analyst ─────────────────────────────────────────
    print("\n[Agent 2] Analyst running (LLM call)...")
    analyst = sdk.run_analyst("graph_guided")
    analyst_d = analyst.to_dict()
    print(f"  Tokens used : {analyst_d['input_tokens']} in / {analyst_d['output_tokens']} out")
    print(f"  Suspects found: {len(analyst_d['suspects'])}")
    for i, s in enumerate(analyst_d["suspects"], 1):
        print(f"  [{i}] {s['node_id']} @ line {s['line_number']} "
              f"(confidence {s['confidence']:.2f})")
        print(f"       {s['reasoning'][:100]}")

    top = analyst.top_suspect()
    if top is None:
        print("\nNo suspects found — cannot run Rewriter.")
        return

    print(f"\n  Top suspect: {top.node_id} @ line {top.line_number}")

    # ── Agent 3: Rewriter ────────────────────────────────────────
    print("\n[Agent 3] Rewriter running (LLM call)...")
    rewriter = sdk.run_rewriter(analyst)
    if rewriter is None:
        print("  Rewriter returned None (no suspect with line number).")
        return

    rw_d = rewriter.to_dict()
    print(f"  Explanation : {rw_d['explanation']}")
    print(f"  Diff summary:\n{rw_d['diff_summary']}")
    print(f"  Fixed code  :\n{rw_d['fixed_code']}")

    # ── Write report ─────────────────────────────────────────────
    lines = [
        "# Real Agent Pipeline Output",
        "",
        "## Agent 1 — Navigator",
        "",
        f"- Total files: **{nav_d['total_files']}**",
        f"- Scoped to hot communities: **{nav_d['scoped_files']}** files",
        "",
        "Scoped paths:",
    ]
    for p in nav_d["scoped_paths"]:
        lines.append(f"  - `{p}`")

    lines += [
        "",
        "---",
        "",
        "## Agent 2 — Analyst (real LLM)",
        "",
        f"- Input tokens: **{analyst_d['input_tokens']}**",
        f"- Output tokens: **{analyst_d['output_tokens']}**",
        f"- Suspects identified: **{len(analyst_d['suspects'])}**",
        "",
        "### Suspects",
        "",
        "| Rank | Node | File | Line | Confidence | Reasoning |",
        "|------|------|------|------|-----------|-----------|",
    ]
    for i, s in enumerate(analyst_d["suspects"], 1):
        lines.append(
            f"| {i} | `{s['node_id']}` | `{s['file_path']}` "
            f"| {s['line_number']} | {s['confidence']:.2f} "
            f"| {s['reasoning'][:80]} |"
        )

    lines += [
        "",
        "---",
        "",
        "## Agent 3 — Rewriter (real LLM)",
        "",
        f"**Top suspect:** `{top.node_id}` @ line {top.line_number}",
        "",
        "### Proposed fix",
        "",
        f"**Explanation:** {rw_d['explanation']}",
        "",
        "**Diff:**",
        "```diff",
        rw_d["diff_summary"],
        "```",
        "",
        "**Fixed code:**",
        "```python",
        rw_d["fixed_code"],
        "```",
    ]

    content = "\n".join(lines)
    Path(OUT_FILE).write_text(content, encoding="utf-8")
    print(f"\n-> Written to {OUT_FILE}")


if __name__ == "__main__":
    main()
