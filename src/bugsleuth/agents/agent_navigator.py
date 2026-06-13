"""Agent 1 — Repo Navigator.

Verifies the local repository clone, builds a file inventory, and
scopes the investigation to the relevant subset of files.  Does not
make LLM calls; all I/O is local filesystem access.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from bugsleuth.constants import HOT_COMMUNITIES


@dataclass
class FileEntry:
    path: str
    relative_path: str
    size_bytes: int
    is_test: bool


@dataclass
class NavigatorOutput:
    repo_path: str
    bug_id: str
    all_files: list[FileEntry]
    scoped_files: list[FileEntry]
    mode: str
    graph_community_ids: list[int] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "repo_path": self.repo_path,
            "bug_id": self.bug_id,
            "mode": self.mode,
            "total_files": len(self.all_files),
            "scoped_files": len(self.scoped_files),
            "scoped_paths": [f.relative_path for f in self.scoped_files],
            "graph_community_ids": self.graph_community_ids,
        }


class RepoNotFoundError(Exception):
    """Raised when the local repository path does not exist."""


class AgentNavigator:
    """Agent 1: repo navigation and bug-scope selection.

    In graph-guided mode, scopes the file list to communities identified
    in graph.json as relevant (non-zero relevance nodes).  In naive mode,
    returns all Python files for sequential reading.
    """

    _HOT_COMMUNITIES = HOT_COMMUNITIES

    def __init__(
        self,
        repo_path: str,
        graph_json_path: str,
        mode: str = "graph_guided",
    ) -> None:
        self._repo = Path(repo_path)
        self._graph_json = Path(graph_json_path)
        self._mode = mode

    def run(self, bug_id: str) -> NavigatorOutput:
        """Build inventory and return scoped NavigatorOutput."""
        if not self._repo.exists():
            raise RepoNotFoundError(f"Repository not found: {self._repo}")

        all_files = self._list_python_files()

        if self._mode == "graph_guided":
            scoped, community_ids = self._scope_by_graph(all_files)
        else:
            scoped = all_files
            community_ids = []

        return NavigatorOutput(
            repo_path=str(self._repo),
            bug_id=bug_id,
            all_files=all_files,
            scoped_files=scoped,
            mode=self._mode,
            graph_community_ids=community_ids,
        )

    # ── internals ─────────────────────────────────────────────────────────────

    def _list_python_files(self) -> list[FileEntry]:
        entries = []
        for p in sorted(self._repo.rglob("*.py")):
            rel = p.relative_to(self._repo)
            entries.append(FileEntry(
                path=str(p),
                relative_path=str(rel),
                size_bytes=p.stat().st_size,
                is_test="test" in rel.parts[0].lower() if rel.parts else False,
            ))
        return entries

    def _scope_by_graph(
        self, all_files: list[FileEntry]
    ) -> tuple[list[FileEntry], list[int]]:
        """Return files whose graph nodes belong to hot communities."""
        if not self._graph_json.exists():
            return all_files, []

        raw = json.loads(self._graph_json.read_text(encoding="utf-8"))
        hot_files: set[str] = set()
        for node in raw.get("nodes", []):
            if node.get("community") in self._HOT_COMMUNITIES:
                file_rel = node.get("file", "")
                if file_rel:
                    # Normalise to forward slashes for cross-platform comparison
                    hot_files.add(file_rel.replace("\\", "/"))

        def _norm(p: str) -> str:
            return p.replace("\\", "/")

        scoped = [f for f in all_files if _norm(f.relative_path) in hot_files]
        return scoped or all_files, self._HOT_COMMUNITIES
