"""Task F/E extension — Token Efficiency Dashboard (assets/token_comparison.png)."""

from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np

# ── palette ───────────────────────────────────────────────────────────────────
BG  = "#1e1e2e"
BOX = "#313244"
TEXT = "#cdd6f4"
RED = "#f38ba8"
GRN = "#a6e3a1"
BLU = "#89b4fa"
YEL = "#f9e2af"
MAV = "#cba6f7"
GRY = "#6c7086"
OUT  = Path("assets/token_comparison.png")


def _load(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _apply_style(ax, title: str) -> None:
    ax.set_facecolor(BOX)
    ax.tick_params(colors=TEXT, labelsize=8)
    ax.set_title(title, color=TEXT, fontsize=9, fontweight="bold",
                 fontfamily="monospace", pad=6)
    for spine in ax.spines.values():
        spine.set_edgecolor(GRY)


def panel_a(ax, naive: dict, guided: dict) -> None:
    _apply_style(ax, "A — Tokens per Agent × Mode")
    labels  = ["analyst\nnaive", "rewriter\nnaive",
                "analyst\nguided", "rewriter\nguided"]
    n_recs = {r["agent"]: r for r in naive["records"]}
    g_recs = {r["agent"]: r for r in guided["records"]}
    inp = [n_recs["analyst"]["input_tokens"],  n_recs["rewriter"]["input_tokens"],
           g_recs["analyst"]["input_tokens"],  g_recs["rewriter"]["input_tokens"]]
    out = [n_recs["analyst"]["output_tokens"], n_recs["rewriter"]["output_tokens"],
           g_recs["analyst"]["output_tokens"], g_recs["rewriter"]["output_tokens"]]
    x = np.arange(len(labels))
    colors_in  = [RED, RED, GRN, GRN]
    colors_out = [MAV, MAV, BLU, BLU]
    bars_in = ax.bar(x, inp, color=colors_in, alpha=0.85, label="input")
    ax.bar(x, out, bottom=inp, color=colors_out, alpha=0.85, label="output")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, color=TEXT, fontsize=7.5)
    ax.set_ylabel("Tokens", color=TEXT, fontsize=8)
    ax.yaxis.set_tick_params(labelcolor=TEXT)
    for bar, v in zip(bars_in, inp, strict=False):
        if v > 1000:
            ax.text(bar.get_x() + bar.get_width()/2, v/2,
                    f"{v//1000}K", ha="center", va="center",
                    fontsize=7, color="white", fontweight="bold")
    ax.legend(fontsize=7, framealpha=0.3, facecolor=BOX,
              labelcolor=TEXT, loc="upper right")


def panel_b(ax, naive: dict, guided: dict) -> None:
    _apply_style(ax, "B — Files Read per Call")
    labels = ["analyst\nnaive", "rewriter\nnaive",
               "analyst\nguided", "rewriter\nguided"]
    n_recs = {r["agent"]: r for r in naive["records"]}
    g_recs = {r["agent"]: r for r in guided["records"]}
    vals = [n_recs["analyst"]["files_read"],  n_recs["rewriter"]["files_read"],
            g_recs["analyst"]["files_read"],  g_recs["rewriter"]["files_read"]]
    clrs = [RED, RED, GRN, GRN]
    y = np.arange(len(labels))
    bars = ax.barh(y, vals, color=clrs, alpha=0.85)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, color=TEXT, fontsize=7.5)
    ax.set_xlabel("Files / pages", color=TEXT, fontsize=8)
    ax.xaxis.set_tick_params(labelcolor=TEXT)
    for bar, v in zip(bars, vals, strict=False):
        ax.text(bar.get_width() + 0.4, bar.get_y() + bar.get_height()/2,
                str(v), va="center", color=TEXT, fontsize=8)


def panel_c(ax) -> None:
    _apply_style(ax, "C — Compression Layer Breakdown")
    labels = ["Community\nfilter\n(41%)", "Vault\nabstraction\n(44%)",
               "Snippet\nextraction\n(15%)"]
    sizes  = [41, 44, 15]
    colors = [BLU, GRN, YEL]
    wedges, texts = ax.pie(sizes, colors=colors, startangle=90,
                           wedgeprops={"edgecolor": BG, "linewidth": 1.5})
    for t, lbl in zip(wedges, labels, strict=False):
        angle = (t.theta1 + t.theta2) / 2
        x = 1.35 * np.cos(np.radians(angle))
        y = 1.35 * np.sin(np.radians(angle))
        ax.text(x, y, lbl, ha="center", va="center",
                color=TEXT, fontsize=7, fontfamily="monospace")
    ax.set_aspect("equal")


def panel_d(ax) -> None:
    _apply_style(ax, "D — Agent Decision Matrix")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    cols = ["Mode", "Suspect", "Line", "Conf", "Correct?"]
    rows = [
        ["naive",        "tenumerate\n(numpy)", "35", "0.85", "No"],
        ["graph_guided", "contrib.\ntenumerate", "41", "0.99", "Yes"],
    ]
    col_x = [0.02, 0.22, 0.55, 0.70, 0.83]
    header_y = 0.82
    for cx, col in zip(col_x, cols, strict=False):
        ax.text(cx, header_y, col, color=YEL, fontsize=7.5,
                fontweight="bold", fontfamily="monospace", va="center")
    ax.axhline(0.76, color=GRY, lw=0.8, xmin=0.01, xmax=0.99)
    row_y = [0.58, 0.32]
    row_colors = [RED, GRN]
    for ry, row, rc in zip(row_y, rows, row_colors, strict=False):
        ax.add_patch(mpatches.FancyBboxPatch(
            (0.01, ry - 0.12), 0.97, 0.26,
            boxstyle="round,pad=0.01", facecolor=BG,
            edgecolor=rc, linewidth=1.2))
        for cx, cell in zip(col_x, row, strict=False):
            ax.text(cx, ry, cell, color=TEXT, fontsize=7,
                    fontfamily="monospace", va="center")
    ax.text(0.5, 0.08, "22.9x fewer tokens | 96.3% input reduction",
            ha="center", color=YEL, fontsize=8,
            fontweight="bold", fontfamily="monospace")


def main() -> None:
    naive  = _load("reports/naive_tokens.json")
    guided = _load("reports/graph_guided_tokens.json")

    fig, axes = plt.subplots(2, 2, figsize=(13, 8), facecolor=BG,
                             gridspec_kw={"hspace": 0.45, "wspace": 0.35})
    panel_a(axes[0][0], naive, guided)
    panel_b(axes[0][1], naive, guided)
    panel_c(axes[1][0])
    panel_d(axes[1][1])

    fig.suptitle("BugSleuth — Token Efficiency Dashboard (tqdm/1)",
                 color=TEXT, fontsize=13, fontweight="bold",
                 fontfamily="monospace", y=0.98)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    print(f"Saved: {OUT}  ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
