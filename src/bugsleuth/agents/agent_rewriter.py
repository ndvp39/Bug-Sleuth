"""Agent 3 — Code Rewriter.

Receives the top suspect from AgentAnalyst, fetches only the enclosing
function snippet (never the full file), calls the LLM for a fix, and
returns the proposed change with an explanation.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from bugsleuth.agents.agent_analyst import LLMClient, SuspectNode
from bugsleuth.agents.snippet_extractor import Snippet, extract_snippet
from bugsleuth.constants import LLM_MAX_TOKENS, LLM_MODEL
from bugsleuth.shared.gatekeeper import ApiGatekeeper

_SYSTEM = """\
You are BugSleuth Agent 3 (Code Rewriter).
You receive a short code snippet and a bug description.
Output ONLY a JSON block tagged ```fix with keys:
  "fixed_code"   — the corrected snippet (full function replacement)
  "explanation"  — one-sentence description of the change
  "diff_summary" — the minimal diff in unified diff format
Do not output anything outside the ```fix block.
"""


@dataclass
class RewriterOutput:
    suspect_node_id: str
    original_snippet: Snippet
    fixed_code: str
    explanation: str
    diff_summary: str
    input_tokens: int
    output_tokens: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "suspect_node_id": self.suspect_node_id,
            "file_path": self.original_snippet.text and
                         f"lines {self.original_snippet.start_line}"
                         f"–{self.original_snippet.end_line}",
            "fixed_code": self.fixed_code,
            "explanation": self.explanation,
            "diff_summary": self.diff_summary,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
        }


class FullFileRejectedError(Exception):
    """Raised if caller attempts to pass a path with no line number."""


class AgentRewriter:
    """Agent 3: snippet-scoped code fix proposer.

    Enforces the constraint that only a specific function is read —
    never an entire file.
    """

    _MODEL = LLM_MODEL
    _MAX_TOKENS = LLM_MAX_TOKENS

    def __init__(
        self,
        repo_path: str,
        gatekeeper: ApiGatekeeper,
        llm_client: LLMClient,
    ) -> None:
        self._repo = Path(repo_path)
        self._gk = gatekeeper
        self._llm = llm_client

    def run(self, suspect: SuspectNode) -> RewriterOutput:
        if suspect.line_number is None:
            raise FullFileRejectedError(
                f"Suspect {suspect.node_id!r} has no line number — "
                "refusing to read entire file."
            )

        abs_path = Path(self._repo / suspect.file_path)
        # Strip leading module-name prefix if the LLM included it (e.g. "tqdm/contrib/…")
        if not abs_path.exists():
            parts = Path(suspect.file_path).parts
            if len(parts) > 1:
                stripped = Path(*parts[1:])
                candidate = self._repo / stripped
                if candidate.exists():
                    abs_path = candidate
        snippet = extract_snippet(str(abs_path), suspect.line_number)

        prompt = (
            f"Bug location: `{suspect.node_id}` "
            f"(file `{suspect.file_path}`, line {suspect.line_number})\n"
            f"Confidence: {suspect.confidence:.0%}\n"
            f"Reasoning: {suspect.reasoning}\n\n"
            f"```python\n{snippet.text}\n```\n\n"
            "Propose the minimal fix."
        )

        response = self._gk.call(
            "llm_api",
            self._llm.create_message,
            model=self._MODEL,
            max_tokens=self._MAX_TOKENS,
            system=_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )

        raw: str = response.content[0].text
        fix = self._parse_fix(raw)
        usage = getattr(response, "usage", None)
        return RewriterOutput(
            suspect_node_id=suspect.node_id,
            original_snippet=snippet,
            fixed_code=fix.get("fixed_code", ""),
            explanation=fix.get("explanation", ""),
            diff_summary=fix.get("diff_summary", ""),
            input_tokens=getattr(usage, "input_tokens", 0),
            output_tokens=getattr(usage, "output_tokens", 0),
        )

    @staticmethod
    def _parse_fix(text: str) -> dict[str, str]:
        match = re.search(r"```fix\s*(\{.*?})\s*```", text, re.DOTALL)
        if not match:
            return {}
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return {}
