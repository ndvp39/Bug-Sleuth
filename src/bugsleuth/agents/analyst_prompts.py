"""Prompt builder for AgentAnalyst — Five-Step Inference Protocol."""

from __future__ import annotations

SYSTEM_PROMPT = """\
You are BugSleuth Agent 2 (Graph Analyst). You follow the Five-Step Inference Protocol:
1. OBS  — State only what the graph shows; do not interpret yet.
2. REL  — Read edge type, direction, and label.
3. CONF — Distinguish EXTRACTED (static import) from INFERRED edges.
4. CTX  — Check layer, community, tests, and architectural rationale.
5. SRC  — Open only the specific source snippet to confirm or refute.

Rules:
- Read index.md BEFORE any source file.
- Read at most 2-3 source files total.
- Output suspects as a JSON block tagged ```suspects.
- Each suspect must have: node_id, file_path, line_number, confidence (0.0-1.0), reasoning.
"""

_SUSPECTS_SCHEMA = """\
```suspects
[
  {
    "node_id": "<graph node id>",
    "file_path": "<relative file path>",
    "line_number": <int or null>,
    "confidence": <float 0.0-1.0>,
    "reasoning": "<one sentence>"
  }
]
```"""


def build_analyst_prompt(index_content: str, hot_content: str, mode: str) -> str:
    """Return the user-turn prompt for the analyst LLM call."""
    mode_instruction = (
        "You are in GRAPH-GUIDED mode. Use only the vault context below "
        "to identify suspects. Do NOT read any files not mentioned in hot.md."
        if mode == "graph_guided"
        else
        "You are in NAIVE mode. You may read any file in the repository "
        "to locate the bug. Prefer systematic file-by-file reading."
    )
    return (
        f"{mode_instruction}\n\n"
        f"## obsidian/index.md\n\n{index_content}\n\n"
        f"## obsidian/hot.md\n\n{hot_content}\n\n"
        f"Apply the Five-Step Inference Protocol and output your suspect list "
        f"using this exact format:\n\n{_SUSPECTS_SCHEMA}"
    )
