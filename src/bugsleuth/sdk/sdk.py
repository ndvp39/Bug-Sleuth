"""BugSleuthSDK — single entry point for all business logic.

The CLI and any external caller interact only with this class.
No agent, service, or config logic lives outside the SDK boundary.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from bugsleuth.agents.agent_analyst import AgentAnalyst, AnalystOutput
from bugsleuth.agents.agent_navigator import AgentNavigator, NavigatorOutput
from bugsleuth.agents.agent_rewriter import AgentRewriter, RewriterOutput
from bugsleuth.services.graph_service import GraphService
from bugsleuth.shared.config import ConfigManager
from bugsleuth.shared.gatekeeper import ApiGatekeeper


def _make_anthropic_client() -> Any:
    """Lazy-import anthropic and return a thin wrapper matching LLMClient."""
    import anthropic  # noqa: PLC0415

    client = anthropic.Anthropic()

    class _Wrapper:
        def create_message(self, **kwargs: Any) -> Any:
            return client.messages.create(**kwargs)

    return _Wrapper()


class BugSleuthSDK:
    """Facade over all BugSleuth operations.

    All parameters default to values in config/setup.json so the CLI
    can call ``BugSleuthSDK().run()`` with zero arguments.
    """

    def __init__(self, config_dir: str = "config") -> None:
        self._cfg = ConfigManager(config_dir)
        self._gk = ApiGatekeeper(self._cfg.services_config)
        project = self._cfg.selected_bug.split("/")[0]
        self._repo_path = str(Path(self._cfg.data_path) / project / project)

    # ── public interface ──────────────────────────────────────────────────────

    def run_graph_analysis(
        self,
        target_dir: str | None = None,
        output_dir: str | None = None,
    ) -> dict[str, str]:
        """Run Grphify-equivalent graph analysis; return artifact paths."""
        t = target_dir or self._repo_path
        o = output_dir or self._cfg.artifacts_path
        return GraphService(t, o).run()

    def run_navigator(self, mode: str | None = None) -> NavigatorOutput:
        """Run Agent 1: repo navigation and file scoping."""
        m = mode or self._cfg.mode
        repo = self._repo_path
        graph = str(Path(self._cfg.artifacts_path) / "graph.json")
        return AgentNavigator(repo, graph, mode=m).run(self._cfg.selected_bug)

    def run_analyst(self, mode: str | None = None) -> AnalystOutput:
        """Run Agent 2: graph-guided suspect identification."""
        m = mode or self._cfg.mode
        llm = _make_anthropic_client()
        return AgentAnalyst(
            self._cfg.obsidian_vault_path, self._gk, llm, mode=m
        ).run()

    def run_rewriter(
        self,
        analyst_output: AnalystOutput,
    ) -> RewriterOutput | None:
        """Run Agent 3: snippet-scoped code fix. Returns None if no suspects."""
        suspect = analyst_output.top_suspect()
        if suspect is None:
            return None
        repo = self._repo_path
        llm = _make_anthropic_client()
        return AgentRewriter(repo, self._gk, llm).run(suspect)

    def run(self, mode: str | None = None) -> dict[str, Any]:
        """Execute the full three-agent pipeline; return combined results."""
        m = mode or self._cfg.mode
        nav = self.run_navigator(m)
        analyst = self.run_analyst(m)
        rewriter = self.run_rewriter(analyst)
        return {
            "mode": m,
            "navigator": nav.to_dict(),
            "analyst": analyst.to_dict(),
            "rewriter": rewriter.to_dict() if rewriter else None,
        }

    # ── accessors ─────────────────────────────────────────────────────────────

    @property
    def config(self) -> ConfigManager:
        return self._cfg

    @property
    def gatekeeper(self) -> ApiGatekeeper:
        return self._gk
