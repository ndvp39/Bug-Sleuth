"""Immutable project-wide constants.

Values here are fixed by the assignment specification and must not be
changed without updating the corresponding documentation.
"""

# Agent workflow modes (from PROJECT.md Task E)
MODE_NAIVE = "naive"
MODE_GRAPH_GUIDED = "graph_guided"

# Graph edge confidence types (from PROJECT.md — Edge Type Reference)
EDGE_EXTRACTED = "EXTRACTED"
EDGE_INFERRED = "INFERRED"
EDGE_AMBIGUOUS = "AMBIGUOUS"

# Obsidian vault entry-point filenames (from PROJECT.md Task A)
OBSIDIAN_INDEX = "index.md"
OBSIDIAN_HOT = "hot.md"

# LLM settings (model pinned to assignment specification)
LLM_MODEL = "claude-sonnet-4-6"
LLM_MAX_TOKENS = 1024

# Graph communities that contain the tqdm/1 bug area (contrib + tests_contrib)
HOT_COMMUNITIES = [10, 17]

# Config version expected by this codebase (from guidelines §7.1)
EXPECTED_CONFIG_VERSION = "1.00"
