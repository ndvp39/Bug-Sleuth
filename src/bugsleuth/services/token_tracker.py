"""Token usage tracker for BugSleuth pipeline runs.

Records every LLM call (agent name, mode, input/output tokens, files read)
and provides per-mode totals and a markdown summary for the token comparison
report (Task E).
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class CallRecord:
    """One LLM call captured by the tracker."""
    agent: str
    mode: str
    input_tokens: int
    output_tokens: int
    files_read: int = 0
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass
class ModeTotals:
    """Accumulated statistics for a single run mode."""
    mode: str
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    files_read: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    def to_dict(self) -> dict:
        return {
            "mode": self.mode,
            "calls": self.calls,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "total_tokens": self.total_tokens,
            "files_read": self.files_read,
        }


class TokenTracker:
    """Accumulates LLM token usage across a pipeline run.

    Usage::
        tracker = TokenTracker()
        tracker.record("analyst", "graph_guided", in_tok=3960, out_tok=663, files_read=2)
        tracker.record("rewriter", "graph_guided", in_tok=512, out_tok=256, files_read=1)
        print(tracker.summary())
    """

    def __init__(self) -> None:
        self._records: list[CallRecord] = []

    def record(
        self,
        agent: str,
        mode: str,
        input_tokens: int,
        output_tokens: int,
        files_read: int = 0,
    ) -> CallRecord:
        """Record one LLM call and return the stored CallRecord."""
        rec = CallRecord(
            agent=agent,
            mode=mode,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            files_read=files_read,
        )
        self._records.append(rec)
        return rec

    def totals(self, mode: str) -> ModeTotals:
        """Return accumulated totals for a specific run mode."""
        result = ModeTotals(mode=mode)
        for r in self._records:
            if r.mode == mode:
                result.calls += 1
                result.input_tokens += r.input_tokens
                result.output_tokens += r.output_tokens
                result.files_read += r.files_read
        return result

    def all_records(self) -> list[CallRecord]:
        return list(self._records)

    def modes(self) -> list[str]:
        """Return the distinct modes that have been recorded."""
        seen: list[str] = []
        for r in self._records:
            if r.mode not in seen:
                seen.append(r.mode)
        return seen

    def summary(self) -> str:
        """Return a markdown table summarising token usage per mode."""
        lines = [
            "# Token Usage Summary",
            "",
            "## Per-Call Log",
            "",
            "| # | Agent | Mode | Input | Output | Total | Files read |",
            "|---|-------|------|------:|-------:|------:|-----------:|",
        ]
        for i, r in enumerate(self._records, 1):
            lines.append(
                f"| {i} | {r.agent} | {r.mode} "
                f"| {r.input_tokens:,} | {r.output_tokens:,} "
                f"| {r.total_tokens:,} | {r.files_read} |"
            )

        lines += ["", "## Totals by Mode", "",
                  "| Mode | Calls | Input | Output | Total | Files read |",
                  "|------|------:|------:|-------:|------:|-----------:|"]

        for mode in self.modes():
            t = self.totals(mode)
            lines.append(
                f"| {t.mode} | {t.calls} "
                f"| {t.input_tokens:,} | {t.output_tokens:,} "
                f"| {t.total_tokens:,} | {t.files_read} |"
            )

        return "\n".join(lines)

    def save_json(self, path: str) -> None:
        """Persist all records and totals to a JSON file."""
        data = {
            "records": [asdict(r) for r in self._records],
            "totals": {m: self.totals(m).to_dict() for m in self.modes()},
        }
        Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")

    def save_md(self, path: str) -> None:
        """Write the markdown summary to a file."""
        Path(path).write_text(self.summary(), encoding="utf-8")
