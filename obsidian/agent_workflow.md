# Agent Workflow — BugSleuth Three-Agent Pipeline
## LangGraph · Sequential · Graph-Guided

**← [[index]] | → [[research_questions]] | → [[hot]]**

---

## Overview

BugSleuth uses a **LangGraph StateGraph** to orchestrate three specialised agents in a sequential pipeline. Each agent has a single responsibility and receives only a compacted context — never raw conversation history — to prevent "Lost in the Middle" degradation.

```
START
  │
  ▼
┌─────────────────────────────────────────────┐
│  Agent 1 — Navigator                        │
│  Verifies repo, lists files, scopes to      │
│  hot communities from graph.json            │
└─────────────────┬───────────────────────────┘
                  │  NavigatorOutput.to_dict()
                  ▼
┌─────────────────────────────────────────────┐
│  Agent 2 — Analyst                          │
│  Reads index.md → hot.md → calls LLM with  │
│  Five-Step Inference Protocol prompt        │
└─────────────────┬───────────────────────────┘
                  │  AnalystOutput.to_dict()
                  ▼
┌─────────────────────────────────────────────┐
│  Agent 3 — Rewriter                         │
│  Extracts enclosing function snippet only,  │
│  calls LLM for fix, returns diff + reason   │
└─────────────────┬───────────────────────────┘
                  │  RewriterOutput.to_dict()
                  ▼
                 END
```

---

## Agent 1 — Navigator (`agent_navigator.py`)

| Attribute | Value |
|---|---|
| Input | `bug_id` (from config), `repo_path`, `graph.json` path |
| Output | `NavigatorOutput` — all files + scoped subset |
| LLM calls | **None** — pure local filesystem I/O |
| Token cost | **0 tokens** |

### Responsibility

Verifies the repository clone exists, walks all `.py` files, and in graph-guided mode scopes the file list to only those belonging to Communities 10 and 17 (the hot zone identified in `graph.json`).

### Context compaction at handoff

Only `NavigatorOutput.to_dict()` is forwarded — a small JSON dict containing `total_files`, `scoped_files`, and `scoped_paths`. The full `FileEntry` list is discarded. This prevents dozens of file paths from polluting the Analyst's context window.

### Graph-guided vs naive behaviour

| Mode | Files returned | Token impact |
|---|---|---|
| `graph_guided` | 2 files (Community 10 + 17 only) | Near zero — scoping is free |
| `naive` | All 15 Python files | All paths sent to Analyst context |

---

## Agent 2 — Analyst (`agent_analyst.py`)

| Attribute | Value |
|---|---|
| Input | `obsidian/index.md`, `obsidian/hot.md` |
| Output | `AnalystOutput` — ranked `SuspectNode` list with confidence scores |
| LLM calls | **1** — through `ApiGatekeeper("llm_api")` |
| Token cost | ~800–1,600 tokens (graph-guided) vs ~15,000–20,000 (naive) |

### Responsibility

Applies the **Five-Step Inference Protocol** to identify suspect nodes:

| Step | What the agent does |
|---|---|
| **OBS** | States only what `graph.json` shows — nodes, edges, communities |
| **REL** | Reads edge type (EXTRACTED), direction, and label |
| **CONF** | Confirms all 500 edges are EXTRACTED (100% static confidence) |
| **CTX** | Identifies `contrib` (bridge node, Community 10) as hot zone |
| **SRC** | Reads `contrib/__init__.py` line 41 only — not the full file |

### Prompt design (context compression)

The system prompt encodes the Five-Step Protocol as hard constraints. The user-turn prompt contains only:
- `index.md` (navigation map, ~116 lines)
- `hot.md` (bug context, ~180 lines)
- Output schema for the `suspects` JSON block

No raw source files are in the Analyst's context. The LLM reasons entirely from the vault, then requests one specific snippet.

### Output format

```json
[
  {
    "node_id": "contrib.tenumerate",
    "file_path": "contrib/__init__.py",
    "line_number": 41,
    "confidence": 0.95,
    "reasoning": "start passed to tqdm_class instead of enumerate"
  }
]
```

---

## Agent 3 — Rewriter (`agent_rewriter.py`)

| Attribute | Value |
|---|---|
| Input | Top `SuspectNode` from Analyst + repo path |
| Output | `RewriterOutput` — `fixed_code`, `explanation`, `diff_summary` |
| LLM calls | **1** — through `ApiGatekeeper("llm_api")` |
| Token cost | ~400–800 tokens (snippet only) |

### Responsibility

Fetches the **minimum code needed** for the fix — the enclosing function containing the suspect line, extracted by AST traversal. Never reads a full file.

### Snippet extraction

```python
# Input: file_path="contrib/__init__.py", line_number=41
# AST finds: def tenumerate(...): lines 24–41
# Snippet: 18 lines instead of 81 (22% of file)
```

### Constraint enforcement

`FullFileRejectedError` is raised immediately if the suspect has no `line_number`. This is a hard guard preventing the agent from accidentally reading an entire file when the Analyst returns an imprecise location.

### Output format

```json
{
  "fixed_code": "    return enumerate(tqdm_class(iterable, **tqdm_kwargs), start)",
  "explanation": "Move start from tqdm_class positional arg to enumerate() second arg",
  "diff_summary": "-    return enumerate(tqdm_class(iterable, start, **tqdm_kwargs))\n+    return enumerate(tqdm_class(iterable, **tqdm_kwargs), start)"
}
```

---

## Workflow State and Context Handoffs

```python
class WorkflowState(TypedDict, total=False):
    mode: str                          # "graph_guided" | "naive"
    bug_id: str                        # "tqdm/1"
    navigator_output: dict             # compacted NavigatorOutput
    analyst_output: dict               # compacted AnalystOutput
    rewriter_output: dict | None       # compacted RewriterOutput
    error: str | None                  # set on any agent failure
```

**Compaction rule**: each node calls `.to_dict()` on its output before writing to state. Raw `FileEntry` lists, full vault content, and `Snippet` objects are never stored in state. The LangGraph state remains a small JSON dict throughout the run.

**Error propagation**: if any node sets `state["error"]`, all downstream nodes detect it and return immediately without making LLM calls. This prevents wasted tokens on a corrupted pipeline.

---

## ApiGatekeeper Integration

All LLM calls route through `ApiGatekeeper("llm_api")`:
- Rate limit: 10 requests/minute (from `config/rate_limits.json`)
- Concurrent max: 2
- On overflow: blocks with 0.25s polling until a slot opens (up to 120s)
- Exception on timeout: `RateLimitExceeded`

The Navigator makes zero API calls, so only Agents 2 and 3 consume rate-limit slots — a maximum of 2 calls per full pipeline run.

---

## Running the Workflow

```python
from bugsleuth.sdk.sdk import BugSleuthSDK

sdk = BugSleuthSDK()
result = sdk.run(mode="graph_guided")
# result["navigator"]  → scoped file inventory
# result["analyst"]    → suspects with confidence scores
# result["rewriter"]   → proposed fix diff
```

Or directly via LangGraph:

```python
from bugsleuth.workflow.workflow import run_workflow

state = run_workflow(navigator, analyst, rewriter, bug_id="tqdm/1")
```

---

## Links

- [[index]] — vault navigation map
- [[hot]] — bug context the Analyst reads
- [[research_questions]] — RQ6/RQ7 answered using workflow token counts
- [[bug_report]] — Rewriter output feeds into the bug report
- [[context_compression]] — detailed breakdown of all four compression mechanisms
