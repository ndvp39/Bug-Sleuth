"""Unit tests for AgentAnalyst."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from bugsleuth.agents.agent_analyst import AgentAnalyst, AnalystOutput, SuspectNode
from bugsleuth.agents.analyst_prompts import build_analyst_prompt, SYSTEM_PROMPT
from bugsleuth.shared.gatekeeper import ApiGatekeeper

_GK_CFG = {"default": {"requests_per_minute": 60, "concurrent_max": 5},
           "llm_api": {"requests_per_minute": 10, "concurrent_max": 2}}

_SUSPECTS_JSON = """
```suspects
[
  {
    "node_id": "contrib.tenumerate",
    "file_path": "contrib/__init__.py",
    "line_number": 41,
    "confidence": 0.95,
    "reasoning": "start passed to tqdm_class instead of enumerate"
  }
]
```
"""


class _FakeLLM:
    def __init__(self, text: str = _SUSPECTS_JSON, input_tok: int = 500,
                 output_tok: int = 100) -> None:
        self._text = text
        self._usage = SimpleNamespace(input_tokens=input_tok,
                                      output_tokens=output_tok)
        self.calls: list[dict[str, Any]] = []

    def create_message(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        content = SimpleNamespace(text=self._text)
        return SimpleNamespace(content=[content], usage=self._usage)


def _make_vault(tmp_path: Path) -> Path:
    vault = tmp_path / "obsidian"
    vault.mkdir()
    (vault / "index.md").write_text("# Index\n[[hot]]\n", encoding="utf-8")
    (vault / "hot.md").write_text("# Hot\nBug is in contrib.tenumerate line 41\n",
                                   encoding="utf-8")
    return vault


def test_run_returns_analyst_output(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    llm = _FakeLLM()
    analyst = AgentAnalyst(str(vault), gk, llm, mode="graph_guided")
    out = analyst.run()
    assert isinstance(out, AnalystOutput)


def test_suspects_parsed_correctly(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    llm = _FakeLLM()
    out = AgentAnalyst(str(vault), gk, llm).run()
    assert len(out.suspects) == 1
    s = out.suspects[0]
    assert s.node_id == "contrib.tenumerate"
    assert s.file_path == "contrib/__init__.py"
    assert s.line_number == 41
    assert s.confidence == pytest.approx(0.95)


def test_top_suspect_returns_highest_confidence(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    multi = """```suspects
[
  {"node_id": "a", "file_path": "a.py", "line_number": 1,
   "confidence": 0.3, "reasoning": "low"},
  {"node_id": "b", "file_path": "b.py", "line_number": 2,
   "confidence": 0.9, "reasoning": "high"}
]
```"""
    out = AgentAnalyst(str(vault), gk, _FakeLLM(multi)).run()
    assert out.top_suspect().node_id == "b"


def test_token_counts_recorded(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    out = AgentAnalyst(str(vault), gk, _FakeLLM(input_tok=300,
                                                 output_tok=80)).run()
    assert out.input_tokens == 300
    assert out.output_tokens == 80


def test_llm_receives_system_prompt(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    llm = _FakeLLM()
    AgentAnalyst(str(vault), gk, llm).run()
    assert llm.calls[0]["system"] == SYSTEM_PROMPT


def test_llm_prompt_contains_vault_content(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    llm = _FakeLLM()
    AgentAnalyst(str(vault), gk, llm).run()
    prompt_text = llm.calls[0]["messages"][0]["content"]
    assert "index.md" in prompt_text
    assert "hot.md" in prompt_text


def test_missing_vault_page_handled_gracefully(tmp_path):
    vault = tmp_path / "obsidian"
    vault.mkdir()
    # Only index.md present; hot.md missing
    (vault / "index.md").write_text("# Index\n", encoding="utf-8")
    gk = ApiGatekeeper(_GK_CFG)
    llm = _FakeLLM()
    out = AgentAnalyst(str(vault), gk, llm).run()
    prompt_text = llm.calls[0]["messages"][0]["content"]
    assert "hot.md not found" in prompt_text


def test_malformed_suspects_json_returns_empty(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    out = AgentAnalyst(str(vault), gk, _FakeLLM("no JSON here")).run()
    assert out.suspects == []


def test_top_suspect_none_when_no_suspects(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    out = AgentAnalyst(str(vault), gk, _FakeLLM("no JSON here")).run()
    assert out.top_suspect() is None


def test_to_dict_has_all_keys(tmp_path):
    vault = _make_vault(tmp_path)
    gk = ApiGatekeeper(_GK_CFG)
    d = AgentAnalyst(str(vault), gk, _FakeLLM()).run().to_dict()
    for key in ("mode", "input_tokens", "output_tokens", "suspects"):
        assert key in d


def test_naive_mode_prompt_differs(tmp_path):
    vault = _make_vault(tmp_path)
    guided = build_analyst_prompt("idx", "hot", "graph_guided")
    naive = build_analyst_prompt("idx", "hot", "naive")
    assert "GRAPH-GUIDED" in guided
    assert "NAIVE" in naive
