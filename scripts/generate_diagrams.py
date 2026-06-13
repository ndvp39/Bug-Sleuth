"""Generate architectural block diagram and OOP diagram for tqdm.

Produces:
  assets/block_diagram.png  — 4-layer architectural overview
  assets/oop_diagram.png    — class hierarchy and composition

Run with: uv run python scripts/generate_diagrams.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from _diagram_block import generate_block_diagram
from _diagram_oop import generate_oop_diagram

ASSETS_DIR = Path("assets")


if __name__ == "__main__":
    ASSETS_DIR.mkdir(exist_ok=True)
    print("Generating diagrams…")
    generate_block_diagram(ASSETS_DIR / "block_diagram.png")
    generate_oop_diagram(ASSETS_DIR / "oop_diagram.png")
    print("Done.")
