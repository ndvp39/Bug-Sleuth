"""ObsidianService — reads, writes, and navigates the Obsidian vault.

Vault pages use standard Obsidian wiki-link syntax: [[page_name]].
The service resolves those links to file paths and builds a bidirectional
link index so agents can navigate the vault without reading every page.
"""

from __future__ import annotations

import re
from pathlib import Path


_WIKI_LINK = re.compile(r"\[\[([^\]|#]+?)(?:[|#][^\]]*)?\]\]")


class PageNotFoundError(Exception):
    """Raised when a requested vault page does not exist."""


class ObsidianService:
    """Read/write interface for an Obsidian-style markdown vault.

    All page names are stem-only (no `.md` extension) to match the
    ``[[page_name]]`` syntax used in vault links.
    """

    def __init__(self, vault_path: str) -> None:
        self._vault = Path(vault_path)
        self._vault.mkdir(parents=True, exist_ok=True)

    # ── basic I/O ─────────────────────────────────────────────────────────────

    def read_page(self, name: str) -> str:
        """Return the content of *name*.md; raises PageNotFoundError if absent."""
        path = self._page_path(name)
        if not path.exists():
            raise PageNotFoundError(f"Vault page not found: {name}.md")
        return path.read_text(encoding="utf-8")

    def write_page(self, name: str, content: str) -> None:
        """Write (or overwrite) *name*.md with *content*."""
        self._page_path(name).write_text(content, encoding="utf-8")

    def page_exists(self, name: str) -> bool:
        return self._page_path(name).exists()

    def list_pages(self) -> list[str]:
        """Return stem names of all .md files in the vault root."""
        return sorted(p.stem for p in self._vault.glob("*.md"))

    # ── link resolution ───────────────────────────────────────────────────────

    def resolve_links(self, content: str) -> list[str]:
        """Extract all [[link]] targets from *content* as stem names."""
        return list(dict.fromkeys(_WIKI_LINK.findall(content)))

    def get_outlinks(self, name: str) -> list[str]:
        """Return pages that *name* links to (outbound links)."""
        return self.resolve_links(self.read_page(name))

    def get_backlinks(self, name: str) -> dict[str, list[str]]:
        """Return {page_name: [matched_links]} for all pages linking to *name*."""
        results: dict[str, list[str]] = {}
        for page in self.list_pages():
            if page == name:
                continue
            try:
                links = self.get_outlinks(page)
            except PageNotFoundError:
                continue
            matched = [lnk for lnk in links if lnk.lower() == name.lower()]
            if matched:
                results[page] = matched
        return results

    def orphan_pages(self) -> list[str]:
        """Return pages with no inbound links from any other vault page."""
        all_pages = set(self.list_pages())
        linked: set[str] = set()
        for page in all_pages:
            try:
                for lnk in self.get_outlinks(page):
                    linked.add(lnk.lower())
            except PageNotFoundError:
                continue
        return sorted(p for p in all_pages if p.lower() not in linked)

    # ── internal helpers ──────────────────────────────────────────────────────

    def _page_path(self, name: str) -> Path:
        stem = name if not name.endswith(".md") else name[:-3]
        return self._vault / f"{stem}.md"
