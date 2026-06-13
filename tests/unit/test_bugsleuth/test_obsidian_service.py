"""Unit tests for ObsidianService."""

from __future__ import annotations

from pathlib import Path

import pytest

from bugsleuth.services.obsidian_service import ObsidianService, PageNotFoundError


def _svc(tmp_path: Path) -> ObsidianService:
    return ObsidianService(str(tmp_path / "vault"))


def test_write_and_read_page(tmp_path):
    svc = _svc(tmp_path)
    svc.write_page("index", "# Index\n[[hot]]\n")
    assert svc.read_page("index") == "# Index\n[[hot]]\n"


def test_read_missing_page_raises(tmp_path):
    svc = _svc(tmp_path)
    with pytest.raises(PageNotFoundError, match="missing"):
        svc.read_page("missing")


def test_page_exists_true_and_false(tmp_path):
    svc = _svc(tmp_path)
    svc.write_page("exists", "content")
    assert svc.page_exists("exists") is True
    assert svc.page_exists("nope") is False


def test_list_pages_returns_stems(tmp_path):
    svc = _svc(tmp_path)
    svc.write_page("alpha", "a")
    svc.write_page("beta", "b")
    svc.write_page("gamma", "c")
    assert svc.list_pages() == ["alpha", "beta", "gamma"]


def test_resolve_links_extracts_targets(tmp_path):
    svc = _svc(tmp_path)
    content = "See [[hot]] and [[architecture]] for details [[hot]]."
    links = svc.resolve_links(content)
    assert links == ["hot", "architecture"]  # deduped, order-preserved


def test_resolve_links_handles_aliases(tmp_path):
    svc = _svc(tmp_path)
    links = svc.resolve_links("[[hot|Bug Zone]] and [[architecture#section]]")
    assert "hot" in links
    assert "architecture" in links


def test_get_outlinks_returns_linked_pages(tmp_path):
    svc = _svc(tmp_path)
    svc.write_page("index", "Links to [[hot]] and [[god_nodes]].")
    assert svc.get_outlinks("index") == ["hot", "god_nodes"]


def test_get_backlinks_finds_referrers(tmp_path):
    svc = _svc(tmp_path)
    svc.write_page("index", "[[hot]] [[architecture]]")
    svc.write_page("architecture", "[[hot]] is the hot zone.")
    svc.write_page("hot", "# Hot")
    backlinks = svc.get_backlinks("hot")
    assert "index" in backlinks
    assert "architecture" in backlinks
    assert "hot" not in backlinks


def test_get_backlinks_empty_when_no_referrers(tmp_path):
    svc = _svc(tmp_path)
    svc.write_page("lonely", "# Alone")
    assert svc.get_backlinks("lonely") == {}


def test_orphan_pages_detects_unlinked_pages(tmp_path):
    svc = _svc(tmp_path)
    svc.write_page("index", "[[hot]]")
    svc.write_page("hot", "[[index]]")
    svc.write_page("orphan", "no links here")
    orphans = svc.orphan_pages()
    assert "orphan" in orphans
    assert "index" not in orphans
    assert "hot" not in orphans


def test_write_overwrites_existing_page(tmp_path):
    svc = _svc(tmp_path)
    svc.write_page("page", "v1")
    svc.write_page("page", "v2")
    assert svc.read_page("page") == "v2"


def test_vault_created_if_missing(tmp_path):
    vault_path = str(tmp_path / "new" / "vault")
    svc = ObsidianService(vault_path)
    svc.write_page("test", "hello")
    assert Path(vault_path, "test.md").exists()
