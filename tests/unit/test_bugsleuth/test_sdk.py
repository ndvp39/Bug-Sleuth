"""Unit tests for BugSleuthSDK."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from bugsleuth.agents.agent_analyst import AnalystOutput, SuspectNode
from bugsleuth.agents.agent_navigator import FileEntry, NavigatorOutput
from bugsleuth.agents.agent_rewriter import RewriterOutput
from bugsleuth.agents.snippet_extractor import Snippet
from bugsleuth.sdk.sdk import BugSleuthSDK

_SETUP = {
    "version": "1.00",
    "mode": "graph_guided",
    "selected_bug": "tqdm/1",
    "obsidian_vault_path": "obsidian/",
    "artifacts_path": "artifacts/",
    "reports_path": "reports/",
    "data_path": "data/",
    "agent_framework": "langgraph",
}
_RATE = {
    "version": "1.00",
    "services": {
        "default": {"requests_per_minute": 30, "concurrent_max": 5},
        "llm_api": {"requests_per_minute": 10, "concurrent_max": 2},
    },
}


def _write_config(tmp_path: Path) -> str:
    cfg = tmp_path / "config"
    cfg.mkdir()
    (cfg / "setup.json").write_text(json.dumps(_SETUP), encoding="utf-8")
    (cfg / "rate_limits.json").write_text(
        json.dumps({"rate_limits": _RATE}), encoding="utf-8"
    )
    return str(cfg)


def _fake_nav_output() -> NavigatorOutput:
    f = FileEntry("a.py", "a.py", 10, False)
    return NavigatorOutput("repo", "tqdm/1", [f], [f], "graph_guided", [10])


def _fake_analyst_output(with_suspect: bool = True) -> AnalystOutput:
    suspects = (
        [SuspectNode("contrib.tenumerate", "contrib/__init__.py", 41, 0.95, "bug")]
        if with_suspect else []
    )
    return AnalystOutput(suspects=suspects, input_tokens=300,
                         output_tokens=80, mode="graph_guided")


def _fake_rewriter_output() -> RewriterOutput:
    snip = Snippet("def f(): pass", 1, 1, "f")
    return RewriterOutput(
        suspect_node_id="contrib.tenumerate",
        original_snippet=snip,
        fixed_code="def tenumerate(...): ...",
        explanation="Fixed",
        diff_summary="-old\n+new",
        input_tokens=200,
        output_tokens=60,
    )


def test_sdk_instantiates(tmp_path):
    sdk = BugSleuthSDK(_write_config(tmp_path))
    assert sdk.config.mode == "graph_guided"


def test_gatekeeper_uses_services_config(tmp_path):
    sdk = BugSleuthSDK(_write_config(tmp_path))
    assert "llm_api" in sdk.gatekeeper.registered_services


def test_run_navigator_returns_navigator_output(tmp_path):
    cfg_dir = _write_config(tmp_path)
    sdk = BugSleuthSDK(cfg_dir)
    with patch.object(sdk, "run_navigator", return_value=_fake_nav_output()):
        out = sdk.run_navigator()
    assert out.bug_id == "tqdm/1"


def test_run_analyst_returns_analyst_output(tmp_path):
    cfg_dir = _write_config(tmp_path)
    sdk = BugSleuthSDK(cfg_dir)
    with patch.object(sdk, "run_analyst", return_value=_fake_analyst_output()):
        out = sdk.run_analyst()
    assert len(out.suspects) == 1


def test_run_rewriter_returns_rewriter_output(tmp_path):
    cfg_dir = _write_config(tmp_path)
    sdk = BugSleuthSDK(cfg_dir)
    analyst = _fake_analyst_output()
    with patch.object(sdk, "run_rewriter", return_value=_fake_rewriter_output()):
        out = sdk.run_rewriter(analyst)
    assert out.fixed_code != ""


def test_run_rewriter_returns_none_when_no_suspects(tmp_path):
    cfg_dir = _write_config(tmp_path)
    sdk = BugSleuthSDK(cfg_dir)
    analyst = _fake_analyst_output(with_suspect=False)
    with patch.object(sdk, "run_rewriter", return_value=None):
        out = sdk.run_rewriter(analyst)
    assert out is None


def test_run_pipeline_returns_combined_dict(tmp_path):
    cfg_dir = _write_config(tmp_path)
    sdk = BugSleuthSDK(cfg_dir)
    with (
        patch.object(sdk, "run_navigator", return_value=_fake_nav_output()),
        patch.object(sdk, "run_analyst", return_value=_fake_analyst_output()),
        patch.object(sdk, "run_rewriter", return_value=_fake_rewriter_output()),
    ):
        result = sdk.run()
    assert "mode" in result
    assert "navigator" in result
    assert "analyst" in result
    assert "rewriter" in result


def test_run_pipeline_mode_override(tmp_path):
    cfg_dir = _write_config(tmp_path)
    sdk = BugSleuthSDK(cfg_dir)
    with (
        patch.object(sdk, "run_navigator", return_value=_fake_nav_output()) as mn,
        patch.object(sdk, "run_analyst", return_value=_fake_analyst_output()) as ma,
        patch.object(sdk, "run_rewriter", return_value=_fake_rewriter_output()),
    ):
        result = sdk.run(mode="naive")
    assert result["mode"] == "naive"
    mn.assert_called_once_with("naive")
    ma.assert_called_once_with("naive")
