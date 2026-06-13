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
