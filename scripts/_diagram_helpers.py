"""Shared colour palette and drawing primitives for diagram scripts."""

from __future__ import annotations

from matplotlib.patches import FancyBboxPatch

# ── shared palette ─────────────────────────────────────────────────────────────
C_BG = "#f8f9fa"
C_WHITE = "#ffffff"
C_LIGHT_GREY = "#e8eaf0"
C_ARROW = "#404040"

# ── block diagram palette ──────────────────────────────────────────────────────
C_CORE = "#1f4e79"
C_RENDER = "#2e75b6"
C_EXT = "#ed7d31"
C_TEST = "#70ad47"
C_BUG = "#c00000"

# ── OOP diagram palette ────────────────────────────────────────────────────────
C_CLS = "#1f4e79"
C_MIXIN = "#5b2c6f"
C_WRAPPER = "#117a65"
C_CONTRIB = "#b03a2e"
C_INH = "#1f4e79"
C_COMP = "#117a65"
C_USE = "#b7950b"


def _box(ax, x, y, w, h, color, text, fontsize=9, text_color="white", radius=0.02):
    """Draw a filled rounded-rectangle box with centred text."""
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.01,rounding_size={radius}",
        linewidth=1.2, edgecolor=color, facecolor=color, zorder=3,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center",
        fontsize=fontsize, color=text_color, fontweight="bold",
        zorder=4, wrap=True,
    )


def _label_box(ax, x, y, w, h, color, label, fontsize=8):
    """Draw a light-background box with coloured label text."""
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.01,rounding_size=0.015",
        linewidth=0.8, edgecolor=color, facecolor=C_LIGHT_GREY, zorder=3,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2, y + h / 2, label,
        ha="center", va="center",
        fontsize=fontsize, color=color, fontweight="bold", zorder=4,
    )


def _arrow(ax, x1, y1, x2, y2, color=C_ARROW, label="", style="->"):
    """Draw an annotated arrow between two points."""
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops={"arrowstyle": style, "color": color, "lw": 1.2,
                    "connectionstyle": "arc3,rad=0.0"},
        zorder=5,
    )
    if label:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx + 0.01, my, label, fontsize=7, color=color, zorder=6)


def cls_box(ax, x, y, w, h, name, methods, color, stereotype="class"):
    """Draw a UML-style class box with header and method list."""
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
    ax.text(x + w / 2, y + h - 0.21, f"«{stereotype}»  {name}",
            ha="center", va="center", fontsize=8,
            color="white", fontweight="bold", zorder=5)
    for i, m in enumerate(methods):
        ax.text(x + 0.1, y + h - 0.55 - i * 0.28, m,
                fontsize=7, color="#333333", zorder=5, va="top")


def inh_arrow(ax, x1, y1, x2, y2):
    """Draw a solid inheritance arrow."""
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops={"arrowstyle": "-|>", "color": C_INH, "lw": 1.4,
                    "mutation_scale": 14, "connectionstyle": "arc3,rad=0.0"},
        zorder=6,
    )


def comp_arrow(ax, x1, y1, x2, y2, label=""):
    """Draw a dashed composition arrow."""
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops={"arrowstyle": "-|>", "color": C_COMP, "lw": 1.2,
                    "linestyle": "dashed", "mutation_scale": 12,
                    "connectionstyle": "arc3,rad=0.0"},
        zorder=6,
    )
    if label:
        ax.text((x1 + x2) / 2 + 0.05, (y1 + y2) / 2,
                label, fontsize=6.5, color=C_COMP)


def use_arrow(ax, x1, y1, x2, y2, label=""):
    """Draw a dotted usage arrow."""
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops={"arrowstyle": "-|>", "color": C_USE, "lw": 1.1,
                    "linestyle": "dotted", "mutation_scale": 11,
                    "connectionstyle": "arc3,rad=0.0"},
        zorder=6,
    )
    if label:
        ax.text((x1 + x2) / 2 + 0.05, (y1 + y2) / 2,
                label, fontsize=6.5, color=C_USE)
