"""Scans a Python codebase with AST to extract nodes and EXTRACTED edges."""

from __future__ import annotations

import ast
import os
from pathlib import Path

from bugsleuth.constants import EDGE_EXTRACTED
from bugsleuth.services.graph_models import GraphEdge, GraphNode


class _FileVisitor(ast.NodeVisitor):
    """Walks one file's AST, populating shared nodes and edges collections."""

    def __init__(
        self,
        module_id: str,
        rel_path: str,
        nodes: dict[str, GraphNode],
        edges: list[GraphEdge],
    ) -> None:
        self._module_id = module_id
        self._rel_path = rel_path
        self._nodes = nodes
        self._edges = edges
        self._scope_stack: list[str] = [module_id]

    @property
    def _scope(self) -> str:
        return self._scope_stack[-1]

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        """Register class node, defines edge, and inheritance edges."""
        cls_id = f"{self._scope}.{node.name}"
        self._nodes[cls_id] = GraphNode(
            id=cls_id, label=node.name, node_type="class",
            file=self._rel_path, line=node.lineno,
        )
        self._edges.append(GraphEdge(
            source=self._scope, target=cls_id,
            edge_type=EDGE_EXTRACTED, label="defines",
        ))
        for base in node.bases:
            if isinstance(base, ast.Name):
                self._edges.append(GraphEdge(
                    source=cls_id,
                    target=f"{self._module_id}.{base.id}",
                    edge_type=EDGE_EXTRACTED, label="inherits",
                ))
        self._scope_stack.append(cls_id)
        self.generic_visit(node)
        self._scope_stack.pop()

    def _handle_func(
        self, node: ast.FunctionDef | ast.AsyncFunctionDef,
    ) -> None:
        """Register function node and defines edge."""
        fn_id = f"{self._scope}.{node.name}"
        self._nodes[fn_id] = GraphNode(
            id=fn_id, label=node.name, node_type="function",
            file=self._rel_path, line=node.lineno,
        )
        self._edges.append(GraphEdge(
            source=self._scope, target=fn_id,
            edge_type=EDGE_EXTRACTED, label="defines",
        ))

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._handle_func(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._handle_func(node)

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            self._edges.append(GraphEdge(
                source=self._module_id, target=alias.name,
                edge_type=EDGE_EXTRACTED, label="imports",
            ))

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if node.module:
            self._edges.append(GraphEdge(
                source=self._module_id, target=node.module,
                edge_type=EDGE_EXTRACTED, label="imports_from",
            ))


class CodeScanner:
    """Scans all Python files in a directory tree and builds a code graph."""

    def __init__(self, target_dir: str) -> None:
        """Initialize with the root directory to scan."""
        self._target_dir = Path(target_dir)

    def scan(self) -> tuple[dict[str, GraphNode], list[GraphEdge]]:
        """Walk target_dir, parse every .py file, return nodes and edges."""
        nodes: dict[str, GraphNode] = {}
        edges: list[GraphEdge] = []
        for py_file in sorted(self._target_dir.rglob("*.py")):
            self._scan_file(py_file, nodes, edges)
        return nodes, edges

    def _scan_file(
        self,
        path: Path,
        nodes: dict[str, GraphNode],
        edges: list[GraphEdge],
    ) -> None:
        rel = path.relative_to(self._target_dir)
        parts = rel.parts
        # __init__.py → parent package name (e.g. tqdm/contrib/__init__.py → tqdm.contrib)
        if parts[-1] == "__init__.py":
            module_id = ".".join(parts[:-1]) if len(parts) > 1 else "__init__"
        else:
            module_id = str(rel).replace(os.sep, ".").removesuffix(".py")

        nodes[module_id] = GraphNode(
            id=module_id, label=rel.name, node_type="module",
            file=str(rel), line=0,
        )
        try:
            source = path.read_text(encoding="utf-8", errors="ignore")
            tree = ast.parse(source)
        except SyntaxError:
            return
        _FileVisitor(module_id, str(rel), nodes, edges).visit(tree)
