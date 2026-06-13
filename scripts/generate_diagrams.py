"""Generate architectural block diagram and OOP diagram for tqdm.

Produces:
  assets/block_diagram.png  — 4-layer architectural overview
  assets/oop_diagram.png    — class hierarchy and composition

Run with: uv run python scripts/generate_diagrams.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # non-interactive backend — no display required
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


ASSETS_DIR = Path("assets")
ASSETS_DIR.mkdir(exist_ok=True)


# ── colour palette ────────────────────────────────────────────────────────────
C_CORE = "#1f4e79"
C_RENDER = "#2e75b6"
C_EXT = "#ed7d31"
C_TEST = "#70ad47"
C_BUG = "#c00000"
C_ARROW = "#404040"
C_BG = "#f8f9fa"
C_WHITE = "#ffffff"
C_LIGHT_GREY = "#e8eaf0"


def _box(ax, x, y, w, h, color, text, fontsize=9, text_color="white", radius=0.02):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.01,rounding_size={radius}",
        linewidth=1.2,
        edgecolor=color,
        facecolor=color,
        zorder=3,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center",
        fontsize=fontsize, color=text_color, fontweight="bold",
        zorder=4, wrap=True,
    )


def _label_box(ax, x, y, w, h, color, label, fontsize=8):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.01,rounding_size=0.015",
        linewidth=0.8, edgecolor=color,
        facecolor=C_LIGHT_GREY, zorder=3,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, label,
        ha="center", va="center",
        fontsize=fontsize, color=color, fontweight="bold", zorder=4,
    )


def _arrow(ax, x1, y1, x2, y2, color=C_ARROW, label="", style="->"):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle=style, color=color, lw=1.2,
            connectionstyle="arc3,rad=0.0",
        ),
        zorder=5,
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx + 0.01, my, label, fontsize=7, color=color, zorder=6)


def generate_block_diagram(output_path: Path) -> None:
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

    # ── Layer bands ───────────────────────────────────────────────────────────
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
            linewidth=1.5, edgecolor=color,
            facecolor=color + "18", zorder=1,
        )
        ax.add_patch(band)
        ax.text(
            0.45, (y_bot + y_top) / 2, label,
            fontsize=8, color=color, fontweight="bold",
            va="center", rotation=90, zorder=2,
        )

    # ── CORE layer boxes ──────────────────────────────────────────────────────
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

    # ── RENDERING layer ───────────────────────────────────────────────────────
    _box(ax, 1.2, 4.2, 2.5, 1.0, C_RENDER,
         "notebook.py\ntqdm_notebook\n(Jupyter backend)", fontsize=7.5)
    _box(ax, 4.0, 4.2, 2.0, 1.0, C_RENDER,
         "gui.py\ntqdm_gui\n(Matplotlib)", fontsize=7.5)
    _box(ax, 6.3, 4.2, 3.8, 1.0, C_RENDER,
         "auto.py / autonotebook\n+ legacy aliases\n(37-node compat web)", fontsize=7.5)
    _box(ax, 10.4, 4.2, 2.8, 1.0, C_RENDER,
         "cli.py\n(command-line\ninterface)", fontsize=7.5)

    # ── EXTENSION layer ───────────────────────────────────────────────────────
    _box(ax, 1.2, 2.3, 3.0, 1.1, C_BUG,
         "contrib/__init__.py\ntenumerate / tzip / tmap\n★ BUG HERE (line 41)", fontsize=7.5)
    _box(ax, 4.5, 2.3, 2.5, 1.1, C_EXT,
         "contrib/concurrent.py\nprocess_map\nthread_map", fontsize=7.5)
    _box(ax, 7.3, 2.3, 2.2, 1.1, C_EXT,
         "contrib/keras.py\nTqdmCallback\n(Keras training)", fontsize=7.5)
    _box(ax, 9.8, 2.3, 2.8, 1.1, C_EXT,
         "contrib/itertools.py\nproduct wrapper", fontsize=7.5)

    # ── TEST layer ────────────────────────────────────────────────────────────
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

    # ── Arrows: subclass relationships ────────────────────────────────────────
    _arrow(ax, 2.45, 5.2, 2.45, 6.1, C_RENDER, "subclass")
    _arrow(ax, 5.0, 5.2, 5.0, 6.1, C_RENDER, "subclass")
    _arrow(ax, 7.2, 5.2, 2.9, 6.1, C_RENDER, "subclass")

    # Arrows: extension layer -> core (calls tqdm_class)
    _arrow(ax, 2.7, 3.4, 2.7, 4.2, C_BUG, "calls tqdm_class")
    _arrow(ax, 5.75, 3.4, 5.75, 4.2, C_EXT, "calls tqdm")
    _arrow(ax, 8.4, 3.4, 5.75, 5.2, C_EXT, "calls tqdm")

    # Arrows: test layer -> implementation
    _arrow(ax, 2.3, 1.6, 2.3, 2.3, C_BUG, "tests")
    _arrow(ax, 4.7, 1.6, 4.7, 2.3, C_TEST, "tests")

    # Arrow: std ← utils dependency
    _arrow(ax, 4.7, 7.55, 4.4, 7.55, C_CORE, "imports")

    # Arrow: std ← _monitor
    _arrow(ax, 7.4, 7.55, 6.0, 7.55, C_CORE, "spawns")

    # ── Legend ────────────────────────────────────────────────────────────────
    legend_items = [
        mpatches.Patch(color=C_CORE, label="Core layer"),
        mpatches.Patch(color=C_RENDER, label="Rendering layer"),
        mpatches.Patch(color=C_EXT, label="Extension layer"),
        mpatches.Patch(color=C_TEST, label="Test layer"),
        mpatches.Patch(color=C_BUG, label="Bug location / failing test"),
    ]
    ax.legend(
        handles=legend_items, loc="lower right",
        fontsize=8, framealpha=0.9, edgecolor="#cccccc",
    )

    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=C_BG, edgecolor="none")
    plt.close(fig)
    print(f"  block_diagram -> {output_path}")


def generate_oop_diagram(output_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(16, 11))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 11)
    ax.set_facecolor(C_BG)
    fig.patch.set_facecolor(C_BG)
    ax.axis("off")

    ax.set_title(
        "tqdm — OOP Diagram\n"
        "(class hierarchy · composition · inheritance · usage)",
        fontsize=13, fontweight="bold", pad=12, color="#1a1a2e",
    )

    C_CLS = "#1f4e79"
    C_MIXIN = "#5b2c6f"
    C_WRAPPER = "#117a65"
    C_CONTRIB = "#b03a2e"
    C_UTIL = "#7d6608"
    C_INH = "#1f4e79"
    C_COMP = "#117a65"
    C_USE = "#b7950b"
    C_IMPL = "#922b21"

    def cls_box(x, y, w, h, name, methods, color, stereotype="class"):
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.04",
            linewidth=1.5, edgecolor=color, facecolor=C_WHITE, zorder=3,
        )
        ax.add_patch(box)
        header = FancyBboxPatch(
            (x, y + h - 0.42), w, 0.42,
            boxstyle="round,pad=0.01,rounding_size=0.03",
            linewidth=0, edgecolor=color, facecolor=color, zorder=4,
        )
        ax.add_patch(header)
        ax.text(x + w / 2, y + h - 0.21,
                f"«{stereotype}»  {name}",
                ha="center", va="center", fontsize=8,
                color="white", fontweight="bold", zorder=5)
        for i, m in enumerate(methods):
            ax.text(x + 0.1, y + h - 0.55 - i * 0.28,
                    m, fontsize=7, color="#333333", zorder=5,
                    va="top")

    def inh_arrow(ax, x1, y1, x2, y2):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>", color=C_INH, lw=1.4,
                mutation_scale=14,
                connectionstyle="arc3,rad=0.0",
            ), zorder=6,
        )

    def comp_arrow(ax, x1, y1, x2, y2, label=""):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>", color=C_COMP, lw=1.2,
                linestyle="dashed",
                mutation_scale=12,
                connectionstyle="arc3,rad=0.0",
            ), zorder=6,
        )
        if label:
            ax.text((x1 + x2) / 2 + 0.05, (y1 + y2) / 2,
                    label, fontsize=6.5, color=C_COMP)

    def use_arrow(ax, x1, y1, x2, y2, label=""):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>", color=C_USE, lw=1.1,
                linestyle="dotted",
                mutation_scale=11,
                connectionstyle="arc3,rad=0.0",
            ), zorder=6,
        )
        if label:
            ax.text((x1 + x2) / 2 + 0.05, (y1 + y2) / 2,
                    label, fontsize=6.5, color=C_USE)

    # ── std.tqdm (God Class) ──────────────────────────────────────────────────
    cls_box(5.5, 6.8, 4.5, 3.8, "tqdm  [God Class]",
            ["+ __init__(iterable, desc, total, ...)",
             "+ __iter__() -> Iterator",
             "+ update(n) -> None",
             "+ display() -> None",
             "+ format_meter(...) -> str",
             "+ close() -> None",
             "+ write(s, file, ...) -> None",
             "· bc=0.0052  · out_deg=15+"],
            C_CLS)

    # ── tqdm_notebook ─────────────────────────────────────────────────────────
    cls_box(0.3, 6.8, 3.8, 2.4, "tqdm_notebook",
            ["+ __init__(iterable, ...)",
             "+ display() -> None  [override]",
             "+ __iter__() -> Iterator",
             "+ close() -> None  [override]"],
            C_RENDER)

    # ── tqdm_gui ──────────────────────────────────────────────────────────────
    cls_box(0.3, 4.1, 3.8, 2.1, "tqdm_gui",
            ["+ __init__(iterable, ...)",
             "+ display() -> None  [override]",
             "+ __iter__() -> Iterator"],
            C_RENDER)

    # ── TqdmDefaultWriteLock ──────────────────────────────────────────────────
    cls_box(10.5, 7.5, 4.8, 2.9, "TqdmDefaultWriteLock",
            ["+ __enter__() -> None",
             "+ __exit__(...) -> None",
             "+ acquire() -> None",
             "+ release() -> None",
             "+ create_mp_lock() -> Lock",
             "+ create_th_lock() -> RLock"],
            C_CLS)

    # ── ObjectWrapper ─────────────────────────────────────────────────────────
    cls_box(10.5, 4.8, 4.8, 2.3, "ObjectWrapper",
            ["+ __init__(wrapped)",
             "+ __getattr__(name)",
             "+ __setattr__(name, val)",
             "+ wrapper_getattr(name)",
             "+ wrapper_setattr(name, val)"],
            C_WRAPPER)

    # ── SimpleTextIOWrapper ───────────────────────────────────────────────────
    cls_box(10.5, 2.9, 4.8, 1.5, "SimpleTextIOWrapper",
            ["+ __init__(wrapped, encoding)",
             "+ write(s) -> int"],
            C_WRAPPER)

    # ── CallbackIOWrapper ─────────────────────────────────────────────────────
    cls_box(10.5, 1.0, 4.8, 1.5, "CallbackIOWrapper",
            ["+ __init__(callback, stream, method)",
             "# delegates reads/writes"],
            C_WRAPPER)

    # ── Comparable mixin ─────────────────────────────────────────────────────
    cls_box(5.5, 4.1, 4.5, 2.2, "Comparable  [Mixin]",
            ["+ __lt__(other) -> bool  [abstract]",
             "· __le__, __gt__, __ge__,",
             "· __eq__, __ne__  [derived]"],
            C_MIXIN, stereotype="mixin")

    # ── DummyTqdmFile ─────────────────────────────────────────────────────────
    cls_box(0.3, 1.5, 3.8, 1.5, "DummyTqdmFile",
            ["+ write(x, nolock) -> None",
             "# suppresses bare \\n"],
            C_CONTRIB)

    # ── tenumerate (function) ─────────────────────────────────────────────────
    cls_box(0.3, 0.0, 3.8, 1.2, "tenumerate()  ★ BUG",
            ["+ tenumerate(iterable, start=0,",
             "  total, tqdm_class, **kwargs)"],
            C_CONTRIB, stereotype="function")

    # ── TMonitor ─────────────────────────────────────────────────────────────
    cls_box(5.5, 1.2, 4.5, 2.4, "TMonitor  [Thread]",
            ["+ __init__(tqdm_cls, interval)",
             "+ exit(timeout) -> bool",
             "+ get_instances() -> WeakSet",
             "+ report() -> bool"],
            C_CLS, stereotype="thread")

    # ── Inheritance arrows ────────────────────────────────────────────────────
    inh_arrow(ax, 2.2, 9.2, 5.5, 9.2)   # tqdm_notebook -> tqdm
    inh_arrow(ax, 2.2, 5.15, 5.5, 7.5)  # tqdm_gui -> tqdm
    inh_arrow(ax, 11.45, 2.9, 12.9, 4.8)  # SimpleTextIOWrapper -> ObjectWrapper
    inh_arrow(ax, 11.45, 2.5, 12.9, 4.8)  # CallbackIOWrapper -> ObjectWrapper
    inh_arrow(ax, 2.2, 2.5, 10.5, 5.8)   # DummyTqdmFile -> ObjectWrapper

    # ── Composition arrows ────────────────────────────────────────────────────
    comp_arrow(ax, 5.5, 8.5, 10.5, 8.5, "holds lock")
    comp_arrow(ax, 7.75, 6.8, 7.75, 3.3, "uses Comparable")
    comp_arrow(ax, 7.75, 6.8, 7.75, 3.3)

    # ── Usage arrows ─────────────────────────────────────────────────────────
    use_arrow(ax, 2.2, 0.6, 5.5, 7.5, "calls tqdm_class()")
    use_arrow(ax, 7.75, 6.8, 7.75, 3.6, "spawns")

    # ── Legend ────────────────────────────────────────────────────────────────
    from matplotlib.lines import Line2D
    legend_items = [
        mpatches.Patch(color=C_CLS, label="Core class (std.py)"),
        mpatches.Patch(color=C_RENDER, label="Rendering subclass"),
        mpatches.Patch(color=C_WRAPPER, label="Utility wrapper (utils.py)"),
        mpatches.Patch(color=C_MIXIN, label="Mixin"),
        mpatches.Patch(color=C_CONTRIB, label="Extension / bug location"),
        Line2D([0], [0], color=C_INH, lw=1.8, label="Inheritance (solid)"),
        Line2D([0], [0], color=C_COMP, lw=1.4, linestyle="--",
               label="Composition (dashed)"),
        Line2D([0], [0], color=C_USE, lw=1.2, linestyle=":",
               label="Usage (dotted)"),
    ]
    ax.legend(
        handles=legend_items, loc="lower right",
        fontsize=7.5, framealpha=0.92, edgecolor="#cccccc",
        ncol=2,
    )

    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=C_BG, edgecolor="none")
    plt.close(fig)
    print(f"  oop_diagram   -> {output_path}")


if __name__ == "__main__":
    print("Generating diagrams…")
    generate_block_diagram(ASSETS_DIR / "block_diagram.png")
    generate_oop_diagram(ASSETS_DIR / "oop_diagram.png")
    print("Done.")
