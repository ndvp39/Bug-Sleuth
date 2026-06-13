"""Naive baseline run for Task E — sends all 31 Python files to the LLM.

Results: reports/naive_run_output.md, reports/naive_tokens.json
"""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from bugsleuth.sdk.sdk import BugSleuthSDK  # noqa: E402
from bugsleuth.services.token_tracker import TokenTracker  # noqa: E402

_SYSTEM_ANALYST = (
    "You are a bug-finding agent. Read the full Python project below, "
    "identify the most likely bug in tenumerate(), and output suspects JSON."
)
_SYSTEM_REWRITER = "You are a code repair agent."
_SUSPECTS_SCHEMA = (
    "```suspects\n"
    '[{"node_id":"<mod.fn>","file_path":"<rel>","line_number":null,'
    '"confidence":0.0,"reasoning":"<one sentence>"}]\n'
    "```"
)


def _build_prompt(entries: list) -> str:
    parts = [
        "## Bug context\ntqdm/1: `tenumerate(range(9), start=5)` crashes or "
        "produces wrong enumeration start.\n\n## Codebase\n"
    ]
    for e in entries:
        try:
            code = Path(e.path).read_text(encoding="utf-8", errors="replace")
        except OSError:
            code = "[unreadable]"
        parts.append(f"### {e.relative_path}\n```python\n{code}\n```\n")
    parts.append(f"\nOutput your suspects:\n\n{_SUSPECTS_SCHEMA}")
    return "\n".join(parts)


def _client():
    import anthropic  # noqa: PLC0415
    c = anthropic.Anthropic()

    class _W:
        def create_message(self, **kw): return c.messages.create(**kw)

    return _W()


def main() -> None:
    sdk = BugSleuthSDK()
    tracker = TokenTracker()
    llm = _client()

    print("=" * 60)
    print("BugSleuth — Naive Baseline (Task 5.2)")
    print("=" * 60)

    nav = sdk.run_navigator("naive")
    files = nav.all_files
    print(f"\n[Nav] {len(files)} files (naive — no community filter)")

    prompt = _build_prompt(files)
    print(f"[A2]  Prompt: {len(prompt):,} chars (~{len(prompt)//4:,} tokens)")
    print("[A2]  Calling LLM (30-90 s)...")

    r2 = sdk.gatekeeper.call(
        "llm_api", llm.create_message,
        model="claude-sonnet-4-6", max_tokens=1024,
        system=_SYSTEM_ANALYST,
        messages=[{"role": "user", "content": prompt}],
    )
    a2_text = r2.content[0].text
    u2 = r2.usage
    tracker.record("analyst", "naive", u2.input_tokens, u2.output_tokens, len(files))
    print(f"[A2]  {u2.input_tokens:,} in / {u2.output_tokens:,} out")

    print("[A3]  Rewriter (naive — full context)...")
    r3 = sdk.gatekeeper.call(
        "llm_api", llm.create_message,
        model="claude-sonnet-4-6", max_tokens=512,
        system=_SYSTEM_REWRITER,
        messages=[
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": a2_text},
            {"role": "user", "content":
                "Write the corrected tenumerate() with a diff showing the fix."},
        ],
    )
    a3_text = r3.content[0].text
    u3 = r3.usage
    tracker.record("rewriter", "naive", u3.input_tokens, u3.output_tokens, len(files))
    print(f"[A3]  {u3.input_tokens:,} in / {u3.output_tokens:,} out")

    report = "\n".join([
        "# Naive Baseline Run — Output",
        f"\n**Files read:** {len(files)}  **Mode:** naive",
        "\n## Agent 2 — Analyst\n", a2_text,
        "\n## Agent 3 — Rewriter\n", a3_text,
        "\n## Token Summary\n", tracker.summary(),
    ])
    Path("reports/naive_run_output.md").write_text(report, encoding="utf-8")
    tracker.save_json("reports/naive_tokens.json")
    tracker.save_md("reports/naive_token_summary.md")

    print("\n-> reports/naive_run_output.md")
    print("-> reports/naive_tokens.json")
    print(f"\n{tracker.summary()}")


if __name__ == "__main__":
    main()
