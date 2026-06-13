"""Unit tests for the LangGraph workflow."""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock

import pytest

from bugsleuth.agents.agent_analyst import AnalystOutput, SuspectNode
from bugsleuth.agents.agent_navigator import FileEntry, NavigatorOutput
from bugsleuth.agents.agent_rewriter import RewriterOutput
from bugsleuth.agents.snippet_extractor import Snippet
from bugsleuth.workflow.workflow import WorkflowState, run_workflow


def _nav(with_files: bool = True) -> MagicMock:
    f = FileEntry("a.py", "a.py", 10, False)
    out = NavigatorOutput("repo", "tqdm/1", [f] if with_files else [],
                          [f] if with_files else [], "graph_guided", [10])
    m = MagicMock()
    m.run.return_value = out
    return m


def _analyst(with_suspect: bool = True) -> MagicMock:
    suspects = (
        [SuspectNode("contrib.tenumerate", "contrib/__init__.py", 41, 0.95, "bug")]
        if with_suspect else []
    )
    out = AnalystOutput(suspects=suspects, input_tokens=300,
                        output_tokens=80, mode="graph_guided")
    m = MagicMock()
    m.run.return_value = out
    return m


def _rewriter() -> MagicMock:
    snip = Snippet("def f(): pass", 1, 1, "f")
    out = RewriterOutput(
        suspect_node_id="contrib.tenumerate",
        original_snippet=snip,
        fixed_code="def tenumerate(...): ...",
        explanation="Fixed",
        diff_summary="-old\n+new",
        input_tokens=200,
        output_tokens=60,
    )
    m = MagicMock()
    m.run.return_value = out
    return m


def test_workflow_returns_state_dict():
    state = run_workflow(_nav(), _analyst(), _rewriter(), "tqdm/1")
    assert isinstance(state, dict)


def test_workflow_populates_all_outputs():
    state = run_workflow(_nav(), _analyst(), _rewriter(), "tqdm/1")
    assert "navigator_output" in state
    assert "analyst_output" in state
    assert "rewriter_output" in state


def test_workflow_navigator_called_with_bug_id():
    nav = _nav()
    run_workflow(nav, _analyst(), _rewriter(), "tqdm/1")
    nav.run.assert_called_once_with("tqdm/1")


def test_workflow_analyst_called():
    analyst = _analyst()
    run_workflow(_nav(), analyst, _rewriter(), "tqdm/1")
    analyst.run.assert_called_once()


def test_workflow_rewriter_called_with_top_suspect():
    rewriter = _rewriter()
    run_workflow(_nav(), _analyst(), rewriter, "tqdm/1")
    rewriter.run.assert_called_once()
    suspect = rewriter.run.call_args[0][0]
    assert suspect.node_id == "contrib.tenumerate"


def test_workflow_no_suspects_skips_rewriter():
    rewriter = _rewriter()
    state = run_workflow(_nav(), _analyst(with_suspect=False), rewriter, "tqdm/1")
    rewriter.run.assert_not_called()
    assert state["rewriter_output"] is None


def test_workflow_navigator_failure_sets_error():
    nav = MagicMock()
    nav.run.side_effect = RuntimeError("repo gone")
    state = run_workflow(nav, _analyst(), _rewriter(), "tqdm/1")
    assert state.get("error") is not None
    assert "Navigator" in state["error"]


def test_workflow_analyst_failure_sets_error():
    analyst = MagicMock()
    analyst.run.side_effect = RuntimeError("LLM down")
    state = run_workflow(_nav(), analyst, _rewriter(), "tqdm/1")
    assert state.get("error") is not None
    assert "Analyst" in state["error"]


def test_workflow_error_propagation_skips_rewrite():
    nav = MagicMock()
    nav.run.side_effect = RuntimeError("repo gone")
    rewriter = _rewriter()
    run_workflow(nav, _analyst(), rewriter, "tqdm/1")
    rewriter.run.assert_not_called()


def test_workflow_mode_stored_in_state():
    state = run_workflow(_nav(), _analyst(), _rewriter(), "tqdm/1", mode="naive")
    assert state["mode"] == "naive"
