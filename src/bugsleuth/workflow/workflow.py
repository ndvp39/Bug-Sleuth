"""LangGraph workflow — three-agent sequential pipeline.

Graph topology:
  START → navigate → analyse → rewrite → END

Each node receives the full WorkflowState and returns a partial update.
Context is compacted at each handoff: only structured outputs (dicts)
are forwarded, not raw conversation history, keeping the context window
short and signal-rich.
"""

from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from bugsleuth.agents.agent_analyst import AgentAnalyst, AnalystOutput
from bugsleuth.agents.agent_navigator import AgentNavigator, NavigatorOutput
from bugsleuth.agents.agent_rewriter import AgentRewriter, RewriterOutput


class WorkflowState(TypedDict, total=False):
    """Shared state passed between workflow nodes."""

    mode: str
    bug_id: str
    repo_path: str
    graph_json_path: str
    obsidian_path: str
    navigator_output: dict[str, Any]
    analyst_output: dict[str, Any]
    rewriter_output: dict[str, Any] | None
    error: str | None


def build_workflow(
    navigator: AgentNavigator,
    analyst: AgentAnalyst,
    rewriter: AgentRewriter,
) -> Any:
    """Construct and compile the LangGraph StateGraph.

    Agents are injected so tests can substitute fakes without touching
    the real LLM API or filesystem.
    """

    def navigate(state: WorkflowState) -> dict[str, Any]:
        try:
            out: NavigatorOutput = navigator.run(state["bug_id"])
            return {"navigator_output": out.to_dict()}
        except Exception as exc:  # noqa: BLE001
            return {"error": f"Navigator failed: {exc}"}

    def analyse(state: WorkflowState) -> dict[str, Any]:
        if state.get("error"):
            return {}
        try:
            out: AnalystOutput = analyst.run()
            return {"analyst_output": out.to_dict()}
        except Exception as exc:  # noqa: BLE001
            return {"error": f"Analyst failed: {exc}"}

    def rewrite(state: WorkflowState) -> dict[str, Any]:
        if state.get("error"):
            return {}
        analyst_dict = state.get("analyst_output", {})
        suspects = analyst_dict.get("suspects", [])
        if not suspects:
            return {"rewriter_output": None}
        top = max(suspects, key=lambda s: s.get("confidence", 0.0))

        from bugsleuth.agents.agent_analyst import SuspectNode  # noqa: PLC0415
        suspect = SuspectNode(
            node_id=top["node_id"],
            file_path=top["file_path"],
            line_number=top.get("line_number"),
            confidence=top.get("confidence", 0.0),
            reasoning=top.get("reasoning", ""),
        )
        try:
            out: RewriterOutput = rewriter.run(suspect)
            return {"rewriter_output": out.to_dict()}
        except Exception as exc:  # noqa: BLE001
            return {"error": f"Rewriter failed: {exc}"}

    graph = StateGraph(WorkflowState)
    graph.add_node("navigate", navigate)
    graph.add_node("analyse", analyse)
    graph.add_node("rewrite", rewrite)

    graph.set_entry_point("navigate")
    graph.add_edge("navigate", "analyse")
    graph.add_edge("analyse", "rewrite")
    graph.add_edge("rewrite", END)

    return graph.compile()


def run_workflow(
    navigator: AgentNavigator,
    analyst: AgentAnalyst,
    rewriter: AgentRewriter,
    bug_id: str,
    mode: str = "graph_guided",
) -> WorkflowState:
    """Build and invoke the workflow; return the final state."""
    app = build_workflow(navigator, analyst, rewriter)
    initial: WorkflowState = {
        "mode": mode,
        "bug_id": bug_id,
        "error": None,
    }
    return app.invoke(initial)
