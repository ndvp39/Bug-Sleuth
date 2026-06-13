"""Unit tests for ConfigManager."""

from __future__ import annotations

import json

import pytest

from bugsleuth.shared.config import ConfigError, ConfigManager


def _write(tmp_path, setup: dict, rate_limits: dict) -> str:
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir()
    (cfg_dir / "setup.json").write_text(json.dumps(setup), encoding="utf-8")
    (cfg_dir / "rate_limits.json").write_text(
        json.dumps({"rate_limits": rate_limits}), encoding="utf-8"
    )
    return str(cfg_dir)


_VALID_SETUP = {
    "version": "1.00",
    "mode": "graph_guided",
    "selected_bug": "tqdm/1",
    "obsidian_vault_path": "obsidian/",
    "artifacts_path": "artifacts/",
    "reports_path": "reports/",
    "data_path": "data/",
    "agent_framework": "langgraph",
}

_VALID_RATE = {
    "version": "1.00",
    "services": {
        "default": {"requests_per_minute": 30, "concurrent_max": 5},
        "llm_api": {"requests_per_minute": 10, "concurrent_max": 2},
    },
}


def test_loads_valid_config(tmp_path):
    cfg = ConfigManager(_write(tmp_path, _VALID_SETUP, _VALID_RATE))
    assert cfg.mode == "graph_guided"
    assert cfg.selected_bug == "tqdm/1"
    assert cfg.agent_framework == "langgraph"


def test_properties_return_correct_values(tmp_path):
    cfg = ConfigManager(_write(tmp_path, _VALID_SETUP, _VALID_RATE))
    assert cfg.obsidian_vault_path == "obsidian/"
    assert cfg.artifacts_path == "artifacts/"
    assert cfg.reports_path == "reports/"
    assert cfg.data_path == "data/"


def test_services_config_exposed(tmp_path):
    cfg = ConfigManager(_write(tmp_path, _VALID_SETUP, _VALID_RATE))
    svc = cfg.services_config
    assert "default" in svc
    assert svc["llm_api"]["requests_per_minute"] == 10


def test_get_arbitrary_key(tmp_path):
    setup = {**_VALID_SETUP, "custom_key": "custom_value"}
    cfg = ConfigManager(_write(tmp_path, setup, _VALID_RATE))
    assert cfg.get("custom_key") == "custom_value"


def test_get_missing_key_returns_default(tmp_path):
    cfg = ConfigManager(_write(tmp_path, _VALID_SETUP, _VALID_RATE))
    assert cfg.get("nonexistent", "fallback") == "fallback"


def test_missing_setup_file_raises(tmp_path):
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir()
    (cfg_dir / "rate_limits.json").write_text(
        json.dumps({"rate_limits": _VALID_RATE}), encoding="utf-8"
    )
    with pytest.raises(ConfigError, match="not found"):
        ConfigManager(str(cfg_dir))


def test_missing_rate_limits_file_raises(tmp_path):
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir()
    (cfg_dir / "setup.json").write_text(json.dumps(_VALID_SETUP), encoding="utf-8")
    with pytest.raises(ConfigError, match="not found"):
        ConfigManager(str(cfg_dir))


def test_invalid_json_raises(tmp_path):
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir()
    (cfg_dir / "setup.json").write_text("NOT JSON", encoding="utf-8")
    (cfg_dir / "rate_limits.json").write_text(
        json.dumps({"rate_limits": _VALID_RATE}), encoding="utf-8"
    )
    with pytest.raises(ConfigError, match="Invalid JSON"):
        ConfigManager(str(cfg_dir))


def test_version_mismatch_raises(tmp_path):
    bad_setup = {**_VALID_SETUP, "version": "9.99"}
    with pytest.raises(ConfigError, match="Version mismatch"):
        ConfigManager(_write(tmp_path, bad_setup, _VALID_RATE))


def test_missing_version_field_raises(tmp_path):
    no_version = {k: v for k, v in _VALID_SETUP.items() if k != "version"}
    with pytest.raises(ConfigError, match="'version' field missing"):
        ConfigManager(_write(tmp_path, no_version, _VALID_RATE))
