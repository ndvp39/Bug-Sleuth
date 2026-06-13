"""Extract the minimal code snippet containing a target line.

Uses AST to find the enclosing function or class body so the rewriter
receives only the relevant section, never a full file.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Snippet:
    text: str
    start_line: int
    end_line: int
    enclosing_name: str | None


def extract_snippet(
    file_path: str,
    target_line: int,
    context_lines: int = 3,
) -> Snippet:
    """Return the function/method that contains *target_line*.

    Falls back to ±*context_lines* around the target if no enclosing
    function is found (e.g. module-level code).
    """
    source = Path(file_path).read_text(encoding="utf-8")
    lines = source.splitlines()

    enclosing = _find_enclosing_function(source, target_line)
    if enclosing:
        start = enclosing.lineno - 1
        end = _function_end_line(enclosing, len(lines)) - 1
        name = enclosing.name
    else:
        start = max(0, target_line - context_lines - 1)
        end = min(len(lines) - 1, target_line + context_lines - 1)
        name = None

    snippet_lines = lines[start : end + 1]
    return Snippet(
        text="\n".join(snippet_lines),
        start_line=start + 1,
        end_line=end + 1,
        enclosing_name=name,
    )


def _find_enclosing_function(
    source: str, target_line: int
) -> ast.FunctionDef | ast.AsyncFunctionDef | None:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return None

    best: ast.FunctionDef | ast.AsyncFunctionDef | None = None
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        end = getattr(node, "end_lineno", None)
        if end is None:
            continue
        if node.lineno <= target_line <= end:
            if best is None or (node.end_lineno - node.lineno) < (
                best.end_lineno - best.lineno
            ):
                best = node
    return best


def _function_end_line(
    node: ast.FunctionDef | ast.AsyncFunctionDef, total_lines: int
) -> int:
    end = getattr(node, "end_lineno", None)
    return end if end is not None else total_lines
