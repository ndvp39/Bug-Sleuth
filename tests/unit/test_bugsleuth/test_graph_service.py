"""Integration-style unit tests for GraphService."""

import json
import textwrap
from pathlib import Path

import pytest

from bugsleuth.services.graph_service import GraphService


@pytest.fixture()
def simple_src(tmp_path: Path) -> Path:
    """A temp source directory with one module containing a class and function."""
    src = tmp_path / "src"
    src.mkdir()
    (src / "mod.py").write_text(
        textwrap.dedent("""\
        class MyClass:
            def my_method(self):
                pass

        def helper():
            pass
        """)
    )
    return src


def test_run_creates_graph_json(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    GraphService(str(simple_src), str(out)).run()
    assert (out / "graph.json").exists()


def test_run_creates_graph_html(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    GraphService(str(simple_src), str(out)).run()
    assert (out / "graph.html").exists()


def test_run_creates_graphreport_md(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    GraphService(str(simple_src), str(out)).run()
    assert (out / "GRAPHREPORT.md").exists()


def test_run_returns_correct_keys(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    assert {"graph_json", "graph_html", "report_md"} == set(paths.keys())


def test_graph_json_has_required_fields(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    data = json.loads(Path(paths["graph_json"]).read_text())
    assert "metadata" in data
    assert "nodes" in data
    assert "edges" in data
    assert "communities" in data
    assert "analysis" in data


def test_graph_json_nodes_not_empty(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    data = json.loads(Path(paths["graph_json"]).read_text())
    assert data["metadata"]["node_count"] > 0


def test_graphreport_md_contains_sections(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    content = Path(paths["report_md"]).read_text()
    assert "## Hub Nodes" in content
    assert "## Bridge Nodes" in content
    assert "## God Nodes" in content
    assert "## Communities" in content


def test_run_on_empty_directory(tmp_path: Path) -> None:
    empty_src = tmp_path / "empty"
    empty_src.mkdir()
    out = tmp_path / "out"
    paths = GraphService(str(empty_src), str(out)).run()
    data = json.loads(Path(paths["graph_json"]).read_text())
    assert data["metadata"]["node_count"] == 0


# ── read-back API tests ───────────────────────────────────────────────────────

def test_load_returns_graph_data(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    gd = GraphService.load(paths["graph_json"])
    assert len(gd.nodes) > 0


def test_load_nodes_have_correct_types(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    gd = GraphService.load(paths["graph_json"])
    types = {n.node_type for n in gd.nodes.values()}
    assert "module" in types


def test_hubs_returns_list(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    result = GraphService.hubs(paths["graph_json"])
    assert isinstance(result, list)


def test_bridges_returns_list(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    result = GraphService.bridges(paths["graph_json"])
    assert isinstance(result, list)


def test_god_nodes_returns_list(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    result = GraphService.god_nodes(paths["graph_json"])
    assert isinstance(result, list)


def test_nodes_in_community_returns_correct_nodes(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    gd = GraphService.load(paths["graph_json"])
    if gd.communities:
        comm_id = gd.nodes[list(gd.nodes.keys())[0]].community
        result = GraphService.nodes_in_community(paths["graph_json"], comm_id)
        assert all(n.community == comm_id for n in result)


def test_load_preserves_hub_flags(simple_src: Path, tmp_path: Path) -> None:
    out = tmp_path / "out"
    paths = GraphService(str(simple_src), str(out)).run()
    gd = GraphService.load(paths["graph_json"])
    hub_ids = {n.id for n in gd.nodes.values() if n.is_hub}
    assert hub_ids == set(gd.hubs)
