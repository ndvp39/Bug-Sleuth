"""Run BugSleuth graph analysis on the tqdm buggy codebase.

Prereq: data/tqdm must be cloned and checked out at the buggy commit.
Run with: uv run python scripts/run_graph.py
"""

from __future__ import annotations

import json
import logging
import shutil
from pathlib import Path

from bugsleuth.services.graph_service import GraphService

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

TARGET_DIR = str(Path("data/tqdm/tqdm").resolve())
ARTIFACTS_DIR = str(Path("artifacts").resolve())
REPORTS_DIR = str(Path("reports").resolve())


def main() -> None:
    """Execute graph pipeline and print a summary to stdout."""
    target = Path(TARGET_DIR)
    if not target.exists():
        raise FileNotFoundError(
            f"Target not found: {TARGET_DIR}\n"
            "Run: git clone https://github.com/tqdm/tqdm.git data/tqdm "
            "&& cd data/tqdm && git checkout 8cc777fe8401a05d07f2c97e65d15e4460feab88"
        )

    paths = GraphService(TARGET_DIR, ARTIFACTS_DIR).run()

    # GRAPHREPORT.md belongs in reports/ per PLAN.md §5
    report_src = Path(paths["report_md"])
    report_dst = Path(REPORTS_DIR) / "GRAPHREPORT.md"
    report_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(report_src), str(report_dst))
    paths["report_md"] = str(report_dst)

    data = json.loads(Path(paths["graph_json"]).read_text(encoding="utf-8"))
    meta = data["metadata"]

    print("\n=== BugSleuth Graph Analysis — tqdm bug #1 ===")
    print(f"  Nodes          : {meta['node_count']}")
    print(f"  Edges          : {meta['edge_count']}")
    print(f"  Communities    : {meta['community_count']}")
    print(f"  EXTRACTED edges: {meta['edge_types']['EXTRACTED']}")
    print(f"  Hub nodes      : {len(data['analysis']['hubs'])}")
    print(f"  Bridge nodes   : {len(data['analysis']['bridges'])}")
    print(f"  God nodes      : {len(data['analysis']['god_nodes'])}")
    print("\nArtifacts written:")
    for name, path in paths.items():
        print(f"  {name}: {path}")


if __name__ == "__main__":
    main()
