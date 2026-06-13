"""Generate the architectural block diagram (assets/block_diagram.png)."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from _diagram_helpers import (
    C_BG,
    C_BUG,
    C_CORE,
    C_EXT,
    C_RENDER,
    C_TEST,
    _arrow,
    _box,
)


def generate_block_diagram(output_path: Path) -> None:
    """Produce the 4-layer architectural block diagram and save to output_path."""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 10)
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)
    ax.axis("off")
    ax.set_title(
        "tqdm — Architectural Block Diagram\n"
        "(extracted from code graph · 326 nodes · 26 communities)",
        fontsize=13, fontweight="bold", pad=12, color="#1a1a2e",
    )

    bands = [
        (0.3, 1.8, C_TEST, "LAYER 4 — TEST"),
        (2.1, 3.6, C_EXT, "LAYER 3 — EXTENSION"),
        (4.0, 5.4, C_RENDER, "LAYER 2 — RENDERING"),
        (5.8, 8.8, C_CORE, "LAYER 1 — CORE"),
    ]
    for y_bot, y_top, color, label in bands:
        band = mpatches.FancyBboxPatch(
            (0.2, y_bot), 13.6, y_top - y_bot,
            boxstyle="round,pad=0.05,rounding_size=0.1",
            linewidth=1.5, edgecolor=color, facecolor=color + "18", zorder=1,
        )
        ax.add_patch(band)
        ax.text(0.45, (y_bot + y_top) / 2, label,
                fontsize=8, color=color, fontweight="bold",
                va="center", rotation=90, zorder=2)

    _box(ax, 1.2, 6.1, 3.2, 2.4, C_CORE,
         "std.tqdm\n(God Class)\n40 methods\nbc=0.0052", fontsize=8)
    _box(ax, 4.7, 6.8, 2.4, 1.5, C_CORE,
         "utils\n(God Node)\nbc=0.0058", fontsize=8)
    _box(ax, 7.4, 6.8, 2.1, 1.5, C_CORE,
         "_monitor\nTMonitor\n(daemon thread)", fontsize=8)
    _box(ax, 9.8, 6.8, 2.8, 1.5, C_CORE,
         "__init__ / _main\n(bootstrap\npackage entry)", fontsize=8)
    _box(ax, 4.7, 5.95, 2.4, 0.7, C_CORE,
         "TqdmDefaultWriteLock\n(thread/mp lock)", fontsize=7.5)

    _box(ax, 1.2, 4.2, 2.5, 1.0, C_RENDER,
         "notebook.py\ntqdm_notebook\n(Jupyter backend)", fontsize=7.5)
    _box(ax, 4.0, 4.2, 2.0, 1.0, C_RENDER,
         "gui.py\ntqdm_gui\n(Matplotlib)", fontsize=7.5)
    _box(ax, 6.3, 4.2, 3.8, 1.0, C_RENDER,
         "auto.py / autonotebook\n+ legacy aliases\n(37-node compat web)", fontsize=7.5)
    _box(ax, 10.4, 4.2, 2.8, 1.0, C_RENDER,
         "cli.py\n(command-line\ninterface)", fontsize=7.5)

    _box(ax, 1.2, 2.3, 3.0, 1.1, C_BUG,
         "contrib/__init__.py\ntenumerate / tzip / tmap\n★ BUG HERE (line 41)", fontsize=7.5)
    _box(ax, 4.5, 2.3, 2.5, 1.1, C_EXT,
         "contrib/concurrent.py\nprocess_map\nthread_map", fontsize=7.5)
    _box(ax, 7.3, 2.3, 2.2, 1.1, C_EXT,
         "contrib/keras.py\nTqdmCallback\n(Keras training)", fontsize=7.5)
    _box(ax, 9.8, 2.3, 2.8, 1.1, C_EXT,
         "contrib/itertools.py\nproduct wrapper", fontsize=7.5)

    _box(ax, 1.2, 0.4, 2.2, 1.2, C_TEST,
         "tests_tqdm\n(72 nodes)\ncore bar tests", fontsize=7.5)
    _box(ax, 3.7, 0.4, 2.0, 1.2, C_BUG,
         "tests_contrib\n(6 nodes)\n★ FAILING TEST", fontsize=7.5)
    _box(ax, 6.0, 0.4, 2.0, 1.2, C_TEST,
         "tests_perf\ntests_sync\ntests_pandas", fontsize=7.5)
    _box(ax, 8.3, 0.4, 2.2, 1.2, C_TEST,
         "tests_main\ntests_keras\ntests_itertools", fontsize=7.5)
    _box(ax, 10.8, 0.4, 2.0, 1.2, C_TEST,
         "tests_concurrent\ntests_version", fontsize=7.5)

    _arrow(ax, 2.45, 5.2, 2.45, 6.1, C_RENDER, "subclass")
    _arrow(ax, 5.0, 5.2, 5.0, 6.1, C_RENDER, "subclass")
    _arrow(ax, 7.2, 5.2, 2.9, 6.1, C_RENDER, "subclass")
    _arrow(ax, 2.7, 3.4, 2.7, 4.2, C_BUG, "calls tqdm_class")
    _arrow(ax, 5.75, 3.4, 5.75, 4.2, C_EXT, "calls tqdm")
    _arrow(ax, 8.4, 3.4, 5.75, 5.2, C_EXT, "calls tqdm")
    _arrow(ax, 2.3, 1.6, 2.3, 2.3, C_BUG, "tests")
    _arrow(ax, 4.7, 1.6, 4.7, 2.3, C_TEST, "tests")
    _arrow(ax, 4.7, 7.55, 4.4, 7.55, C_CORE, "imports")
    _arrow(ax, 7.4, 7.55, 6.0, 7.55, C_CORE, "spawns")

    legend_items = [
        mpatches.Patch(color=C_CORE, label="Core layer"),
        mpatches.Patch(color=C_RENDER, label="Rendering layer"),
        mpatches.Patch(color=C_EXT, label="Extension layer"),
        mpatches.Patch(color=C_TEST, label="Test layer"),
        mpatches.Patch(color=C_BUG, label="Bug location / failing test"),
    ]
    ax.legend(handles=legend_items, loc="lower right",
              fontsize=8, framealpha=0.9, edgecolor="#cccccc")

    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=C_BG, edgecolor="none")
    plt.close(fig)
    print(f"  block_diagram -> {output_path}")
