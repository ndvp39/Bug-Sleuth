"""ConfigManager — loads and validates setup.json and rate_limits.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from bugsleuth.constants import EXPECTED_CONFIG_VERSION


class ConfigError(Exception):
    """Raised for missing files, invalid JSON, or version mismatch."""


class ConfigManager:
    """Loads config/setup.json and config/rate_limits.json at construction time.

    Validates that both files declare ``version == EXPECTED_CONFIG_VERSION``
    before exposing any values, so a stale config never silently runs.
    """

    def __init__(self, config_dir: str = "config") -> None:
        base = Path(config_dir)
        self._setup = self._load(base / "setup.json", key=None)
        self._rate_limits = self._load(base / "rate_limits.json", key="rate_limits")
        self._validate_version(self._setup, "setup.json")
        self._validate_version(self._rate_limits, "rate_limits.json")

    # ── public accessors ──────────────────────────────────────────────────────

    @property
    def mode(self) -> str:
        return self._setup["mode"]

    @property
    def selected_bug(self) -> str:
        return self._setup["selected_bug"]

    @property
    def obsidian_vault_path(self) -> str:
        return self._setup["obsidian_vault_path"]

    @property
    def artifacts_path(self) -> str:
        return self._setup["artifacts_path"]

    @property
    def reports_path(self) -> str:
        return self._setup["reports_path"]

    @property
    def data_path(self) -> str:
        return self._setup["data_path"]

    @property
    def agent_framework(self) -> str:
        return self._setup["agent_framework"]

    @property
    def services_config(self) -> dict[str, Any]:
        """Return the services block from rate_limits.json for ApiGatekeeper."""
        return self._rate_limits["services"]

    def get(self, key: str, default: Any = None) -> Any:
        """Retrieve an arbitrary key from setup.json."""
        return self._setup.get(key, default)

    # ── internals ─────────────────────────────────────────────────────────────

    @staticmethod
    def _load(path: Path, key: str | None) -> dict[str, Any]:
        if not path.exists():
            raise ConfigError(f"Config file not found: {path}")
        try:
            data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ConfigError(f"Invalid JSON in {path}: {exc}") from exc
        return data if key is None else data[key]

    @staticmethod
    def _validate_version(data: dict[str, Any], filename: str) -> None:
        version = data.get("version")
        if version is None:
            raise ConfigError(f"'version' field missing in {filename}")
        if version != EXPECTED_CONFIG_VERSION:
            raise ConfigError(
                f"Version mismatch in {filename}: "
                f"expected {EXPECTED_CONFIG_VERSION!r}, got {version!r}"
            )
