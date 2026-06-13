"""Generate the OOP class diagram (assets/oop_diagram.png)."""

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
    C_CLS,
    C_COMP,
    C_CONTRIB,
    C_INH,
    C_MIXIN,
    C_RENDER,
    C_USE,
    C_WRAPPER,
    cls_box,
    comp_arrow,
    inh_arrow,
    use_arrow,
)
from matplotlib.lines import Line2D


def generate_oop_diagram(output_path: Path) -> None:
    """Produce the UOP class hierarchy diagram and save to output_path."""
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

    cls_box(ax, 5.5, 6.8, 4.5, 3.8, "tqdm  [God Class]",
            ["+ __init__(iterable, desc, total, ...)",
             "+ __iter__() -> Iterator",
             "+ update(n) -> None",
             "+ display() -> None",
             "+ format_meter(...) -> str",
             "+ close() -> None",
             "+ write(s, file, ...) -> None",
             "· bc=0.0052  · out_deg=15+"],
            C_CLS)

    cls_box(ax, 0.3, 6.8, 3.8, 2.4, "tqdm_notebook",
            ["+ __init__(iterable, ...)",
             "+ display() -> None  [override]",
             "+ __iter__() -> Iterator",
             "+ close() -> None  [override]"],
            C_RENDER)

    cls_box(ax, 0.3, 4.1, 3.8, 2.1, "tqdm_gui",
            ["+ __init__(iterable, ...)",
             "+ display() -> None  [override]",
             "+ __iter__() -> Iterator"],
            C_RENDER)

    cls_box(ax, 10.5, 7.5, 4.8, 2.9, "TqdmDefaultWriteLock",
            ["+ __enter__() -> None",
             "+ __exit__(...) -> None",
             "+ acquire() -> None",
             "+ release() -> None",
             "+ create_mp_lock() -> Lock",
             "+ create_th_lock() -> RLock"],
            C_CLS)

    cls_box(ax, 10.5, 4.8, 4.8, 2.3, "ObjectWrapper",
            ["+ __init__(wrapped)",
             "+ __getattr__(name)",
             "+ __setattr__(name, val)",
             "+ wrapper_getattr(name)",
             "+ wrapper_setattr(name, val)"],
            C_WRAPPER)

    cls_box(ax, 10.5, 2.9, 4.8, 1.5, "SimpleTextIOWrapper",
            ["+ __init__(wrapped, encoding)",
             "+ write(s) -> int"],
            C_WRAPPER)

    cls_box(ax, 10.5, 1.0, 4.8, 1.5, "CallbackIOWrapper",
            ["+ __init__(callback, stream, method)",
             "# delegates reads/writes"],
            C_WRAPPER)

    cls_box(ax, 5.5, 4.1, 4.5, 2.2, "Comparable  [Mixin]",
            ["+ __lt__(other) -> bool  [abstract]",
             "· __le__, __gt__, __ge__,",
             "· __eq__, __ne__  [derived]"],
            C_MIXIN, stereotype="mixin")

    cls_box(ax, 0.3, 1.5, 3.8, 1.5, "DummyTqdmFile",
            ["+ write(x, nolock) -> None",
             "# suppresses bare \\n"],
            C_CONTRIB)

    cls_box(ax, 0.3, 0.0, 3.8, 1.2, "tenumerate()  ★ BUG",
            ["+ tenumerate(iterable, start=0,",
             "  total, tqdm_class, **kwargs)"],
            C_CONTRIB, stereotype="function")

    cls_box(ax, 5.5, 1.2, 4.5, 2.4, "TMonitor  [Thread]",
            ["+ __init__(tqdm_cls, interval)",
             "+ exit(timeout) -> bool",
             "+ get_instances() -> WeakSet",
             "+ report() -> bool"],
            C_CLS, stereotype="thread")

    inh_arrow(ax, 2.2, 9.2, 5.5, 9.2)
    inh_arrow(ax, 2.2, 5.15, 5.5, 7.5)
    inh_arrow(ax, 11.45, 2.9, 12.9, 4.8)
    inh_arrow(ax, 11.45, 2.5, 12.9, 4.8)
    inh_arrow(ax, 2.2, 2.5, 10.5, 5.8)

    comp_arrow(ax, 5.5, 8.5, 10.5, 8.5, "holds lock")
    comp_arrow(ax, 7.75, 6.8, 7.75, 3.3, "uses Comparable")

    use_arrow(ax, 2.2, 0.6, 5.5, 7.5, "calls tqdm_class()")
    use_arrow(ax, 7.75, 6.8, 7.75, 3.6, "spawns")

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
    ax.legend(handles=legend_items, loc="lower right",
              fontsize=7.5, framealpha=0.92, edgecolor="#cccccc", ncol=2)

    fig.tight_layout()
    fig.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=C_BG, edgecolor="none")
    plt.close(fig)
    print(f"  oop_diagram   -> {output_path}")
