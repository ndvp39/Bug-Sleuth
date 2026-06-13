"""Generate before/after argument-routing diagram for tqdm/1 fix.

Extension Task F/D: visualises the exact argument misrouting that caused the
bug and the correct flow after the fix, as a side-by-side matplotlib figure.
Output: assets/fix_diagram.png
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch
from pathlib import Path

OUT = Path("assets/fix_diagram.png")

# ── colour palette ────────────────────────────────────────────────────────────
C_BG    = "#1e1e2e"
C_RED   = "#f38ba8"
C_GREEN = "#a6e3a1"
C_BLUE  = "#89b4fa"
C_YELL  = "#f9e2af"
C_GREY  = "#6c7086"
C_TEXT  = "#cdd6f4"
C_BOX   = "#313244"


def _box(ax, x, y, w, h, text, color, fontsize=9, bold=False):
    ax.add_patch(mpatches.FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.02", linewidth=1.5,
        edgecolor=color, facecolor=C_BOX,
    ))
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize,
            color=color, fontweight="bold" if bold else "normal",
            fontfamily="monospace", wrap=True,
            multialignment="center")


def _arrow(ax, x0, y0, x1, y1, color, label="", lw=1.5):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw))
    if label:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ax.text(mx + 0.04, my, label, fontsize=7.5, color=color,
                fontfamily="monospace", va="center")


def _panel(ax, title, title_color, lines):
    """lines: list of (kind, *args) drawing instructions."""
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title(title, color=title_color, fontsize=12,
                 fontweight="bold", pad=8, fontfamily="monospace")
    for item in lines:
        kind, *args = item
        if kind == "box":
            _box(ax, *args)
        elif kind == "arrow":
            _arrow(ax, *args)
        elif kind == "text":
            x, y, txt, col, fs = args
            ax.text(x, y, txt, color=col, fontsize=fs,
                    ha="center", va="center", fontfamily="monospace")


def main() -> None:
    fig, (ax_before, ax_after) = plt.subplots(
        1, 2, figsize=(13, 7), facecolor=C_BG,
        gridspec_kw={"wspace": 0.08},
    )

    # ── BEFORE panel ──────────────────────────────────────────────────────────
    _panel(ax_before, "BEFORE (buggy commit 8cc777fe)", C_RED, [
        ("box",  0.50, 0.88, 0.80, 0.10,
         "tenumerate(iterable, start=5, **tqdm_kwargs)", C_TEXT, 8.5, True),

        ("arrow", 0.35, 0.83, 0.25, 0.73, C_RED, "start=5"),
        ("arrow", 0.65, 0.83, 0.75, 0.73, C_GREY),

        ("box",  0.25, 0.66, 0.44, 0.10,
         "tqdm_class(\n  iterable, 5, **tqdm_kwargs)", C_RED, 8.5),
        ("box",  0.75, 0.66, 0.44, 0.10,
         "enumerate(\n  tqdm_result)", C_GREY, 8.5),

        ("arrow", 0.25, 0.61, 0.25, 0.51, C_RED, "desc=5  ← WRONG"),
        ("arrow", 0.75, 0.61, 0.75, 0.51, C_GREY, "no start arg"),

        ("box",  0.25, 0.44, 0.44, 0.10,
         "tqdm.__init__(\n  iterable, desc=5, ...)", C_RED, 8.5),
        ("box",  0.75, 0.44, 0.44, 0.10,
         "enumerate default\nstart = 0", C_GREY, 8.5),

        ("arrow", 0.25, 0.39, 0.25, 0.29, C_RED),
        ("arrow", 0.75, 0.39, 0.75, 0.29, C_GREY),

        ("box",  0.25, 0.22, 0.44, 0.10,
         "TypeError:\n'int' not subscriptable\n(when start ≠ 0)", C_RED, 8),
        ("box",  0.75, 0.22, 0.44, 0.10,
         "Output starts at 0\nregardless of start\n(wrong)", C_GREY, 8),

        ("text", 0.50, 0.07,
         "start is consumed by tqdm as description text\nenumerate() never receives the start value",
         C_RED, 8),
    ])

    # ── AFTER panel ───────────────────────────────────────────────────────────
    _panel(ax_after, "AFTER (fixed)", C_GREEN, [
        ("box",  0.50, 0.88, 0.80, 0.10,
         "tenumerate(iterable, start=5, **tqdm_kwargs)", C_TEXT, 8.5, True),

        ("arrow", 0.35, 0.83, 0.25, 0.73, C_GREY),
        ("arrow", 0.65, 0.83, 0.75, 0.73, C_GREEN, "start=5"),

        ("box",  0.25, 0.66, 0.44, 0.10,
         "tqdm_class(\n  iterable, **tqdm_kwargs)", C_BLUE, 8.5),
        ("box",  0.75, 0.66, 0.44, 0.10,
         "enumerate(\n  tqdm_result, 5)", C_GREEN, 8.5),

        ("arrow", 0.25, 0.61, 0.25, 0.51, C_BLUE),
        ("arrow", 0.75, 0.61, 0.75, 0.51, C_GREEN, "start=5  ← CORRECT"),

        ("box",  0.25, 0.44, 0.44, 0.10,
         "tqdm.__init__(\n  iterable, ...)\ndesc unset ✓", C_BLUE, 8.5),
        ("box",  0.75, 0.44, 0.44, 0.10,
         "enumerate starts\nat 5 ✓", C_GREEN, 8.5),

        ("arrow", 0.25, 0.39, 0.25, 0.29, C_BLUE),
        ("arrow", 0.75, 0.39, 0.75, 0.29, C_GREEN),

        ("box",  0.25, 0.22, 0.44, 0.10,
         "Progress bar renders\nnormally ✓", C_BLUE, 8),
        ("box",  0.75, 0.22, 0.44, 0.10,
         "[(5,0),(6,1),(7,2)…]\nstarts at 5 ✓", C_GREEN, 8),

        ("text", 0.50, 0.07,
         "start bypasses tqdm entirely\nenumerate() receives start as its second positional arg",
         C_GREEN, 8),
    ])

    fig.suptitle(
        "tqdm/1 Fix — Argument Routing: Before vs After",
        color=C_TEXT, fontsize=14, fontweight="bold",
        fontfamily="monospace", y=0.98,
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor=C_BG)
    plt.close(fig)
    print(f"Saved: {OUT}  ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
