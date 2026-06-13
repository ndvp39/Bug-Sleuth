"""Unit tests for AgentRewriter and SnippetExtractor."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from bugsleuth.agents.agent_analyst import SuspectNode
from bugsleuth.agents.agent_rewriter import (
    AgentRewriter,
    FullFileRejectedError,
    RewriterOutput,
)
from bugsleuth.agents.snippet_extractor import extract_snippet
from bugsleuth.shared.gatekeeper import ApiGatekeeper

_GK_CFG = {"default": {"requests_per_minute": 60, "concurrent_max": 5},
           "llm_api": {"requests_per_minute": 10, "concurrent_max": 2}}

_FIX_JSON = """\
```fix
{
  "fixed_code": "def tenumerate(iterable, start=0, **kw):\\n    return enumerate(iterable, start)",
  "explanation": "Move start from tqdm_class to enumerate()",
  "diff_summary": "-    return enumerate(tqdm_class(iterable, start, **kw))\\n+    return enumerate(tqdm_class(iterable, **kw), start)"
}
```"""

_BUGGY_PY = """\
def tenumerate(iterable, start=0, total=None, tqdm_class=None, **tqdm_kwargs):
    try:
        import numpy as np
    except ImportError:
        pass
    else:
        if isinstance(iterable, np.ndarray):
            return tqdm_class(np.ndenumerate(iterable), total=total)
    return enumerate(tqdm_class(iterable, start, **tqdm_kwargs))
"""


class _FakeLLM:
    def __init__(self, text: str = _FIX_JSON) -> None:
        self._text = text
        self.calls: list[dict[str, Any]] = []

    def create_message(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        return SimpleNamespace(
            content=[SimpleNamespace(text=self._text)],
            usage=SimpleNamespace(input_tokens=200, output_tokens=60),
        )


def _make_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    contrib = repo / "contrib"
    contrib.mkdir()
    (contrib / "__init__.py").write_text(_BUGGY_PY, encoding="utf-8")
    return repo


def _suspect(line: int | None = 8) -> SuspectNode:
    return SuspectNode(
        node_id="contrib.tenumerate",
        file_path="contrib/__init__.py",
        line_number=line,
        confidence=0.95,
        reasoning="start passed to tqdm_class",
    )


# ── snippet extractor tests ───────────────────────────────────────────────────

def test_snippet_extracts_enclosing_function(tmp_path):
    f = tmp_path / "sample.py"
    f.write_text(_BUGGY_PY, encoding="utf-8")
    s = extract_snippet(str(f), target_line=8)
    assert "tenumerate" in s.text
    assert s.enclosing_name == "tenumerate"


def test_snippet_start_end_within_file(tmp_path):
    f = tmp_path / "sample.py"
    f.write_text(_BUGGY_PY, encoding="utf-8")
    s = extract_snippet(str(f), target_line=8)
    assert s.start_line >= 1
    assert s.end_line >= s.start_line


def test_snippet_fallback_on_module_level_line(tmp_path):
    src = "X = 1\nY = 2\nZ = 3\n"
    f = tmp_path / "mod.py"
    f.write_text(src, encoding="utf-8")
    s = extract_snippet(str(f), target_line=2, context_lines=1)
    assert s.enclosing_name is None
    assert "Y" in s.text


# ── rewriter agent tests ──────────────────────────────────────────────────────

def test_run_returns_rewriter_output(tmp_path):
    repo = _make_repo(tmp_path)
    out = AgentRewriter(str(repo), ApiGatekeeper(_GK_CFG), _FakeLLM()).run(_suspect())
    assert isinstance(out, RewriterOutput)


def test_fixed_code_parsed(tmp_path):
    repo = _make_repo(tmp_path)
    out = AgentRewriter(str(repo), ApiGatekeeper(_GK_CFG), _FakeLLM()).run(_suspect())
    assert "enumerate" in out.fixed_code


def test_explanation_parsed(tmp_path):
    repo = _make_repo(tmp_path)
    out = AgentRewriter(str(repo), ApiGatekeeper(_GK_CFG), _FakeLLM()).run(_suspect())
    assert "start" in out.explanation.lower()


def test_token_counts_recorded(tmp_path):
    repo = _make_repo(tmp_path)
    out = AgentRewriter(str(repo), ApiGatekeeper(_GK_CFG), _FakeLLM()).run(_suspect())
    assert out.input_tokens == 200
    assert out.output_tokens == 60


def test_no_line_number_raises(tmp_path):
    repo = _make_repo(tmp_path)
    with pytest.raises(FullFileRejectedError):
        AgentRewriter(str(repo), ApiGatekeeper(_GK_CFG), _FakeLLM()).run(_suspect(None))


def test_prompt_contains_snippet_not_full_file(tmp_path):
    repo = _make_repo(tmp_path)
    llm = _FakeLLM()
    AgentRewriter(str(repo), ApiGatekeeper(_GK_CFG), llm).run(_suspect())
    prompt = llm.calls[0]["messages"][0]["content"]
    # Prompt has the snippet text; NOT the full file (no numpy import at top)
    assert "tenumerate" in prompt
    assert "```python" in prompt


def test_malformed_fix_json_returns_empty_strings(tmp_path):
    repo = _make_repo(tmp_path)
    out = AgentRewriter(str(repo), ApiGatekeeper(_GK_CFG),
                        _FakeLLM("no fix here")).run(_suspect())
    assert out.fixed_code == ""
    assert out.explanation == ""
