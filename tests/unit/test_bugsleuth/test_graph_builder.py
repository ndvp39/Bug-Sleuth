"""Unit tests for CodeScanner (graph_builder)."""

from pathlib import Path

import pytest

from bugsleuth.constants import EDGE_EXTRACTED
from bugsleuth.services.graph_builder import CodeScanner


@pytest.fixture()
def single_file(tmp_path: Path) -> Path:
    """A temp directory with one Python file."""
    (tmp_path / "mymod.py").write_text("x = 1\n")
    return tmp_path


def test_scan_creates_module_node(single_file: Path) -> None:
    nodes, _ = CodeScanner(str(single_file)).scan()
    assert "mymod" in nodes
    assert nodes["mymod"].node_type == "module"


def test_scan_finds_function_node(tmp_path: Path) -> None:
    (tmp_path / "mymod.py").write_text("def foo():\n    pass\n")
    nodes, _ = CodeScanner(str(tmp_path)).scan()
    assert "mymod.foo" in nodes
    assert nodes["mymod.foo"].node_type == "function"


def test_scan_finds_async_function_node(tmp_path: Path) -> None:
    (tmp_path / "mymod.py").write_text("async def bar():\n    pass\n")
    nodes, _ = CodeScanner(str(tmp_path)).scan()
    assert "mymod.bar" in nodes


def test_scan_finds_class_node(tmp_path: Path) -> None:
    (tmp_path / "mymod.py").write_text("class MyClass:\n    pass\n")
    nodes, _ = CodeScanner(str(tmp_path)).scan()
    assert "mymod.MyClass" in nodes
    assert nodes["mymod.MyClass"].node_type == "class"


def test_scan_finds_method_inside_class(tmp_path: Path) -> None:
    src = "class A:\n    def method(self):\n        pass\n"
    (tmp_path / "mymod.py").write_text(src)
    nodes, _ = CodeScanner(str(tmp_path)).scan()
    assert "mymod.A.method" in nodes


def test_scan_import_creates_extracted_edge(tmp_path: Path) -> None:
    (tmp_path / "mymod.py").write_text("import os\n")
    _, edges = CodeScanner(str(tmp_path)).scan()
    assert any(e.target == "os" and e.edge_type == EDGE_EXTRACTED for e in edges)


def test_scan_import_from_creates_edge(tmp_path: Path) -> None:
    (tmp_path / "mymod.py").write_text("from pathlib import Path\n")
    _, edges = CodeScanner(str(tmp_path)).scan()
    assert any(e.target == "pathlib" for e in edges)


def test_scan_handles_syntax_error_gracefully(tmp_path: Path) -> None:
    (tmp_path / "broken.py").write_text("def (\n    !invalid\n")
    nodes, _ = CodeScanner(str(tmp_path)).scan()
    assert "broken" in nodes    # module node still registered


def test_init_file_mapped_to_package_name(tmp_path: Path) -> None:
    pkg = tmp_path / "mypkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    nodes, _ = CodeScanner(str(tmp_path)).scan()
    assert "mypkg" in nodes


def test_scan_records_line_numbers(tmp_path: Path) -> None:
    (tmp_path / "mymod.py").write_text("\n\ndef late():\n    pass\n")
    nodes, _ = CodeScanner(str(tmp_path)).scan()
    assert nodes["mymod.late"].line == 3


def test_all_edges_are_extracted(tmp_path: Path) -> None:
    src = "import os\nclass A:\n    def m(self): pass\n"
    (tmp_path / "mymod.py").write_text(src)
    _, edges = CodeScanner(str(tmp_path)).scan()
    assert all(e.edge_type == EDGE_EXTRACTED for e in edges)
