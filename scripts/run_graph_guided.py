"""Graph-guided run for Task E token comparison.

Runs the full three-agent pipeline in graph_guided mode and records
token usage via TokenTracker for comparison against the naive baseline.
Results: reports/graph_guided_run_output.md, reports/graph_guided_tokens.json
"""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from bugsleuth.sdk.sdk import BugSleuthSDK  # noqa: E402
from bugsleuth.services.token_tracker import TokenTracker  # noqa: E402


def main() -> None:
    sdk = BugSleuthSDK()
    tracker = TokenTracker()

    print("=" * 60)
    print("BugSleuth — Graph-Guided Run (Task 5.3)")
    print("=" * 60)

    # ── Agent 1: Navigator (graph-guided — hot communities only) ──
    nav = sdk.run_navigator("graph_guided")
    scoped = nav.scoped_files
    print(f"\n[Nav] {len(nav.all_files)} total -> {len(scoped)} scoped "
          f"(communities {nav.graph_community_ids})")
    for f in scoped:
        print(f"      {f.relative_path}")

    # ── Agent 2: Analyst (graph-guided — vault: index.md + hot.md) ─
    print("\n[A2]  Analyst (vault context)...")
    analyst = sdk.run_analyst("graph_guided")
    a2d = analyst.to_dict()
    tracker.record(
        "analyst", "graph_guided",
        a2d["input_tokens"], a2d["output_tokens"],
        files_read=2,  # index.md + hot.md
    )
    print(f"[A2]  {a2d['input_tokens']:,} in / {a2d['output_tokens']:,} out")
    print(f"[A2]  Suspects: {len(a2d['suspects'])}")
    for s in a2d["suspects"]:
        print(f"      {s['node_id']} @ line {s['line_number']} "
              f"conf={s['confidence']:.2f}")

    top = analyst.top_suspect()
    if top is None:
        print("\n[A2]  No suspects — stopping.")
        return

    # ── Agent 3: Rewriter (graph-guided — 18-line snippet only) ───
    print(f"\n[A3]  Rewriter for {top.node_id} @ line {top.line_number}...")
    rewriter = sdk.run_rewriter(analyst)
    if rewriter is None:
        print("[A3]  Rewriter returned None.")
        return

    rwd = rewriter.to_dict()
    tracker.record(
        "rewriter", "graph_guided",
        rwd["input_tokens"], rwd["output_tokens"],
        files_read=1,  # one snippet from contrib/__init__.py
    )
    print(f"[A3]  {rwd['input_tokens']:,} in / {rwd['output_tokens']:,} out")
    print(f"[A3]  Explanation: {rwd['explanation']}")

    # ── Persist results ───────────────────────────────────────────
    report = "\n".join([
        "# Graph-Guided Run — Output",
        "",
        f"**Mode:** graph_guided  "
        f"**Scoped files:** {len(scoped)} / {len(nav.all_files)}  "
        f"**Communities:** {nav.graph_community_ids}",
        "",
        "## Agent 2 — Analyst",
        "",
        analyst.protocol_trace,
        "",
        "## Agent 3 — Rewriter",
        "",
        f"**Suspect:** `{top.node_id}` @ line {top.line_number}  "
        f"confidence {top.confidence:.2f}",
        "",
        f"**Explanation:** {rwd['explanation']}",
        "",
        "**Diff:**",
        "```diff",
        rwd["diff_summary"],
        "```",
        "",
        "## Token Summary",
        "",
        tracker.summary(),
    ])
    Path("reports/graph_guided_run_output.md").write_text(report, encoding="utf-8")
    tracker.save_json("reports/graph_guided_tokens.json")
    tracker.save_md("reports/graph_guided_token_summary.md")

    print("\n-> reports/graph_guided_run_output.md")
    print("-> reports/graph_guided_tokens.json")
    print(f"\n{tracker.summary()}")


if __name__ == "__main__":
    main()
