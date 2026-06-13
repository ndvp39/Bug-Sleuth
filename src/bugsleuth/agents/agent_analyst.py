"""Agent 2 — Graph Analyst.

Reads obsidian/index.md and obsidian/hot.md, calls the LLM with a
focused Five-Step Inference Protocol prompt, and returns a ranked list
of suspect nodes with confidence scores.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

from bugsleuth.agents.analyst_prompts import SYSTEM_PROMPT, build_analyst_prompt
from bugsleuth.constants import LLM_MAX_TOKENS, LLM_MODEL
from bugsleuth.shared.gatekeeper import ApiGatekeeper


class LLMClient(Protocol):
    """Minimal interface expected from an Anthropic-compatible client."""

    def create_message(
        self,
        model: str,
        max_tokens: int,
        system: str,
        messages: list[dict[str, str]],
    ) -> Any: ...


@dataclass
class SuspectNode:
    node_id: str
    file_path: str
    line_number: int | None
    confidence: float
    reasoning: str


@dataclass
class AnalystOutput:
    suspects: list[SuspectNode]
    input_tokens: int
    output_tokens: int
    mode: str
    protocol_trace: str = ""

    def top_suspect(self) -> SuspectNode | None:
        return max(self.suspects, key=lambda s: s.confidence) if self.suspects else None

    def to_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "suspects": [
                {
                    "node_id": s.node_id,
                    "file_path": s.file_path,
                    "line_number": s.line_number,
                    "confidence": s.confidence,
                    "reasoning": s.reasoning,
                }
                for s in self.suspects
            ],
        }


class AgentAnalyst:
    """Agent 2: graph-guided suspect identification via LLM.

    The LLM client is injected so tests can substitute a fake without
    touching the real Anthropic API.
    """

    _MODEL = LLM_MODEL
    _MAX_TOKENS = LLM_MAX_TOKENS

    def __init__(
        self,
        obsidian_path: str,
        gatekeeper: ApiGatekeeper,
        llm_client: LLMClient,
        mode: str = "graph_guided",
    ) -> None:
        self._vault = Path(obsidian_path)
        self._gk = gatekeeper
        self._llm = llm_client
        self._mode = mode

    def run(self) -> AnalystOutput:
        index_md = self._read_vault_page("index.md")
        hot_md = self._read_vault_page("hot.md")
        prompt = build_analyst_prompt(index_md, hot_md, self._mode)

        response = self._gk.call(
            "llm_api",
            self._llm.create_message,
            model=self._MODEL,
            max_tokens=self._MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        raw_text: str = response.content[0].text
        suspects = self._parse_suspects(raw_text)
        usage = getattr(response, "usage", None)
        return AnalystOutput(
            suspects=suspects,
            input_tokens=getattr(usage, "input_tokens", 0),
            output_tokens=getattr(usage, "output_tokens", 0),
            mode=self._mode,
            protocol_trace=raw_text,
        )

    def _read_vault_page(self, filename: str) -> str:
        path = self._vault / filename
        if not path.exists():
            return f"[{filename} not found]"
        return path.read_text(encoding="utf-8")

    @staticmethod
    def _parse_suspects(text: str) -> list[SuspectNode]:
        match = re.search(r"```suspects\s*(\[.*?])\s*```", text, re.DOTALL)
        if not match:
            return []
        try:
            items: list[dict[str, Any]] = json.loads(match.group(1))
        except json.JSONDecodeError:
            return []
        return [
            SuspectNode(
                node_id=item.get("node_id", ""),
                file_path=item.get("file_path", ""),
                line_number=item.get("line_number"),
                confidence=float(item.get("confidence", 0.0)),
                reasoning=item.get("reasoning", ""),
            )
            for item in items
            if item.get("node_id")
        ]
