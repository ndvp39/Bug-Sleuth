# BugSleuth — AI-Guided Bug Detection with Graph-Navigated Code Analysis

> MSC AI Agents · HW4 / EX04 · 2026  
> **Target repository:** `tqdm` (from soarsmu/BugsInPy)  
> **Bug investigated:** tqdm/1 — `tenumerate()` `start` parameter misrouting (`contrib/__init__.py` line 41)

---

## Table of Contents

1. [Repository Description](#1-repository-description)
2. [Bug Description](#2-bug-description)
3. [Research Questions](#3-research-questions)
4. [Architecture Overview](#4-architecture-overview)
5. [Agent Workflow](#5-agent-workflow)
6. [Grphify and Obsidian Usage](#6-grphify-and-obsidian-usage)
7. [Reverse Engineering Walkthrough](#7-reverse-engineering-walkthrough)
8. [Bug Report](#8-bug-report)
9. [Before / After Comparison](#9-before--after-comparison)
10. [Token Efficiency Comparison](#10-token-efficiency-comparison)
11. [Extensions and Original Ideas](#11-extensions-and-original-ideas)
12. [Run Instructions](#12-run-instructions)

---

## 1. Repository Description

**Chosen repository:** [`tqdm`](https://github.com/tqdm/tqdm) — a fast, extensible Python progress bar library used by millions of projects.

**Why tqdm:**

| Criterion | tqdm |
|---|---|
| Real-world codebase | Yes — widely used, production-grade |
| Clear module boundaries | 4-layer architecture (Core / Rendering / Extensions / Tests) maps cleanly to graph communities |
| Findable bug in BugsInPy | tqdm/1 is a self-contained, one-line misrouting bug — ideal scope |
| Graph-analysable | Static imports only (no dynamic dispatch at module level) → 100% EXTRACTED edges, no AMBIGUOUS noise |
| Isolated bug location | `contrib/` is a peripheral bridge community — bug does not cascade into core |

The codebase was cloned from BugsInPy at commit `8cc777fe8401a05d07f2c97e65d15e4460feab88` (buggy state) into `data/tqdm/`.

---

## 2. Bug Description

**Bug ID:** tqdm/1  
**File:** `tqdm/contrib/__init__.py`  
**Function:** `tenumerate()`  
**Line:** 41  

`tenumerate()` is a thin wrapper that adds a tqdm progress bar to Python's built-in `enumerate()`. It accepts a `start` parameter — the index from which enumeration should begin. Due to a positional-argument misrouting error, `start` was passed to `tqdm_class()` instead of `enumerate()`:

```python
# BUGGY (line 41):
return enumerate(tqdm_class(iterable, start, **tqdm_kwargs))
#                                      ^^^^^  goes to tqdm as `desc`, not to enumerate

# FIXED:
return enumerate(tqdm_class(iterable, **tqdm_kwargs), start)
#                                                     ^^^^^  goes to enumerate correctly
```

**Symptoms:**
- `start=0` (default): silently correct — `desc=0` is falsy and tqdm ignores it
- `start≠0`: `TypeError: 'int' object is not subscriptable` — crash in `format_meter`

**Why it survived:** The test suite only called `tenumerate(a, file=f)` with the default `start=0`. No test ever exercised a non-zero start value.

---

## 3. Research Questions

The following questions guided the investigation (full answers in `obsidian/research_questions.md`):

| # | Question | Short answer |
|---|---|---|
| RQ1 | What is the actual runtime architecture? | 4-layer plugin system (Core / Rendering / Extensions / Tests); `std.py` is the centre, not `__init__.py` |
| RQ2 | Which components are most central? | `std` (bc=0.0116), `utils` (bc=0.0058), `std.tqdm` (bc=0.0052) — scale-free network |
| RQ3 | Where are the God Nodes? | `std.tqdm` (40 methods), `utils` (3 unrelated concerns), `std` module (mixed responsibilities) |
| RQ4 | How are diagrams extracted from sparse code? | AST scan → community detection → centrality → bridge detection → targeted reads |
| RQ5 | What is the root cause? | Positional-arg misrouting: `start` fills `tqdm.__init__`'s `desc` slot instead of `enumerate`'s start slot |
| RQ6 | Advantage of graph navigation? | 96% fewer tokens, higher confidence (0.99 vs 0.85), correct vs wrong suspect |
| RQ7 | How many tokens saved? | 134,203 → 5,865 total (95.6% reduction); 22.9× ratio |
| RQ8 | What would you add next? | Auto test-generation post-fix, impact analysis, incremental vault updates, multi-bug parallelism |

---

## 4. Architecture Overview

### 4.1 tqdm — Target Codebase

tqdm's architecture extracted from the code graph (326 nodes, 500 edges, 26 communities):

```
CORE LAYER        std.py · utils.py · _monitor.py
                      ↓         ↓
RENDERING LAYER   notebook.py · gui.py · auto.py
                      ↓
EXTENSION LAYER → contrib/__init__.py  ← BUG LIVES HERE
                      ↓
TEST LAYER        tests/tests_contrib.py  ← FAILING TEST
```

![Architectural Block Diagram](assets/block_diagram.png)
![OOP Diagram](assets/oop_diagram.png)

### 4.2 BugSleuth — This System

```
External Consumers (CLI / scripts / tests)
        │
        ▼
   ┌─────────┐
   │   SDK   │  ← BugSleuthSDK — single entry point for all logic
   └────┬────┘
        │
   ┌────▼──────────────────────────────────┐
   │  Domain Services                       │
   │  GraphService · ObsidianService        │
   │  TokenTracker · AgentNavigator         │
   │  AgentAnalyst · AgentRewriter          │
   └────┬──────────────────────────────────┘
        │
   ┌────▼──────────────────────────────────┐
   │  Infrastructure                        │
   │  ApiGatekeeper · ConfigManager         │
   │  LLM API (anthropic) · file I/O        │
   └───────────────────────────────────────┘
```

---

## 5. Agent Workflow

BugSleuth uses a **LangGraph StateGraph** with three specialised agents in a sequential pipeline:

```
START → [Agent 1: Navigate] → [Agent 2: Analyse] → [Agent 3: Rewrite] → END
```

| Agent | File | Responsibility | Graph-first behaviour |
|---|---|---|---|
| **Agent 1 — Navigator** | `agent_navigator.py` | Scopes the codebase to the relevant files | Reads `graph.json`, filters by hot-community IDs — returns 2 files instead of 31 |
| **Agent 2 — Analyst** | `agent_analyst.py` | Identifies suspect nodes and root cause | Reads `obsidian/index.md` + `obsidian/hot.md` — never touches raw source |
| **Agent 3 — Rewriter** | `agent_rewriter.py` | Proposes the minimal code fix | Reads only the 18-line `tenumerate()` snippet via `extract_snippet()` |

**Context compaction:** Each agent handoff passes only structured dicts (`WorkflowState`), not conversation history. Raw conversation is never replayed between agents.

![Agent Workflow](assets/block_diagram.png)

---

## 6. Grphify and Obsidian Usage

### 6.1 Graph Generation

BugSleuth's `GraphService` (`src/bugsleuth/services/graph_builder.py`) performs Grphify-equivalent analysis:

1. **AST scan** — walks every `.py` file, extracts modules, classes, functions as nodes and imports/calls as directed edges
2. **Community detection** — `greedy_modularity_communities` partitions 326 nodes into 26 communities
3. **Centrality** — `betweenness_centrality` ranks nodes by cross-community traffic
4. **Bridge detection** — `articulation_points` identifies structural isolation seams
5. **Export** — produces `artifacts/graph.json`, `artifacts/graph.html`, `reports/GRAPHREPORT.md`

### 6.2 Obsidian Vault

The vault (`obsidian/`) is a pre-computed, graph-derived knowledge base that functions as the agent's context instead of raw source:

| Page | Purpose |
|---|---|
| `index.md` | Central entry point — community map, key nodes, graph metrics |
| `hot.md` | Bug hot zone — exact buggy code, root cause, suspect priority list |
| `architecture.md` | 4-layer system structure |
| `god_nodes.md` | God Node analysis for `std`, `utils`, `std.tqdm` |
| `contrib_module.md` | Deep dive into `contrib/__init__.py` — all 8 Community 10 nodes |
| `bug_report.md` | Root cause, fix diff, verification output |
| `reverse_engineering.md` | How the diagrams were derived |
| `research_questions.md` | RQ1–RQ8 answered with graph evidence |
| `agent_workflow.md` | LangGraph pipeline — roles, prompts, compaction |
| `context_compression.md` | Four compression mechanisms |

---

## 7. Reverse Engineering Walkthrough

Full walkthrough in `obsidian/reverse_engineering.md`. Summary:

1. **Run graph builder** on `data/tqdm/tqdm/` → 326 nodes, 500 edges, 26 communities
2. **Label communities** by node ID prefix → 4 architectural layers emerge with no manual labelling
3. **Measure betweenness** → `std` (0.0116) is the architectural centre; `__init__.py` has bc=0.0
4. **Detect bridges** → `contrib` is an articulation point with bc=0.0 — peripheral isolation, not traffic hub
5. **Derive diagrams** from graph data alone — zero source lines read for block diagram or OOP diagram

---

## 8. Bug Report

Full report: `reports/buganalysis.md`

**Root cause:** `start` passed as 2nd positional arg to `tqdm_class()` where it fills the `desc` slot — `enumerate()` never receives it and always starts from 0.

**Fix:**
```diff
-    return enumerate(tqdm_class(iterable, start, **tqdm_kwargs))
+    return enumerate(tqdm_class(iterable, **tqdm_kwargs), start)
```

**Verification — 4 test cases, all PASS:**

| Call | Expected | Result |
|---|---|---|
| `tenumerate(range(9))` | `[(0,0),(1,1)…]` | PASS |
| `tenumerate(range(9), start=5)` | `[(5,0),(6,1)…]` | PASS (was `TypeError` before) |
| `tenumerate(range(5), 1)` | `[(1,0),(2,1)…]` | PASS |
| `tenumerate(range(3), start=2, desc='x')` | `[(2,0),(3,1)…]` | PASS |

---

## 9. Before / After Comparison

### Code

| | Before (buggy commit `8cc777fe`) | After (fixed) |
|---|---|---|
| Line 41 | `return enumerate(tqdm_class(iterable, start, **tqdm_kwargs))` | `return enumerate(tqdm_class(iterable, **tqdm_kwargs), start)` |
| `start=0` | Accidentally correct | Correct |
| `start≠0` | `TypeError: 'int' object is not subscriptable` | Correct enumeration offset |

![Fix Diagram — Argument Routing Before vs After](assets/fix_diagram.png)

### Obsidian Knowledge State

| Vault version | Trigger | Changes |
|---|---|---|
| **1.00** | Initial creation | Bug described as open; suspects listed |
| **1.01** | Post-fix | `index.md`, `hot.md`, `contrib_module.md`, `bug_report.md` updated with fix confirmation, real agent output, and 4-case verification |

---

## 10. Token Efficiency Comparison

![Token Efficiency Dashboard](assets/token_comparison.png)

| Metric | Naive | Graph-Guided | Reduction |
|---|---:|---:|---:|
| Total tokens | 134,203 | 5,865 | **95.6%** |
| Input tokens | 132,912 | 4,853 | 96.3% |
| Files read | 31 | 3 | 90.3% |
| Token ratio | 22.9× | 1× | — |
| Bug found correctly | No | **Yes** | — |
| Top suspect confidence | 0.85 | **0.99** | — |
| Estimated cost | $0.418 | **$0.030** | **93%** |

Full data: `reports/tokencomparison.md` · Raw logs: `reports/naive_tokens.json`, `reports/graph_guided_tokens.json`

---

## 11. Extensions and Original Ideas

Five original extensions were implemented beyond the minimum requirements — one per task:

### F/A — Auto hot.md Generator (`src/bugsleuth/services/hot_generator.py`)

**What:** Automatically generates `obsidian/hot.md` by combining `graph.json` bridge/centrality metadata with `git diff --name-only` output for a given commit hash.

**Why:** Manual hot zone identification requires reading graph output and selecting relevant communities by hand. This extension makes it a single function call: `generate_hot_md(graph_json, repo_dir, commit, output_path)`.

**What it produces:** A structured markdown hot zone page with implementation nodes, test nodes, community groups, bridge/hub/God Node flags — ready for agent consumption with no human input.

---

### F/B — Orphan Component Detector (`src/bugsleuth/services/orphan_detector.py`)

**What:** Identifies structurally isolated or weakly-connected components in the code graph: modules with no inbound edges (never imported), modules with no outbound edges (import nothing), singleton nodes (no edges at all), and dangling bridges (articulation points connecting to only one external community).

**Why:** Structural orphans predict dead code, missing tests, and under-documented extension seams. tqdm/1's bug lived in a dangling bridge cluster (`contrib` → Community 10) — the isolation was the reason it survived undetected.

**What it produces:** `reports/orphan_report.md` with categorised findings and candidate interpretations.

---

### F/C — Centrality-Enhanced Suspect Ranker (`src/bugsleuth/services/suspect_ranker.py`)

**What:** Augments Agent 2's LLM confidence scores with graph structural metrics to produce a `combined_score`:

```
combined_score = confidence × (1 + 10·betweenness + 0.2·bridge + 0.1·hub + 0.15·god_node)
```

**Why:** A node at the architectural periphery (low betweenness, bridge) may receive a lower raw LLM confidence than a central node — even when graph evidence strongly implicates it. The formula boosts structurally significant nodes without overriding the LLM's judgement (a zero-confidence node stays zero).

**What it produces:** A sorted `list[RankedSuspect]` with both raw confidence and combined score, returned by `rank_suspects(suspects, graph_json_path)`.

---

### F/D — Before/After Fix Diagram (`scripts/generate_fix_diagram.py` → `assets/fix_diagram.png`)

**What:** A side-by-side matplotlib visualisation of the exact argument misrouting before the fix and the correct flow after — showing which positional slot each argument occupies in `tqdm_class()` and `enumerate()`.

**Why:** The one-character fix (`start` moved 14 characters to the right) is invisible in a plain diff without understanding the parameter order of two different functions. A diagram makes the bug visible to any reader without reading any code.

**What it produces:** `assets/fix_diagram.png` — a dark-theme, annotated flow diagram with before/after side by side.

---

### F/E — Token Efficiency Dashboard (`scripts/generate_token_chart.py` → `assets/token_comparison.png`)

**What:** A 4-panel matplotlib dashboard visualising the token efficiency comparison:
- **Panel A:** Stacked bar — input/output tokens per agent × mode
- **Panel B:** Horizontal bar — files read per call
- **Panel C:** Pie — compression layer breakdown (community filter / vault abstraction / snippet extraction)
- **Panel D:** Agent Decision Matrix — suspect, line, confidence, and correctness for naive vs. graph-guided

**Why:** The `tokencomparison.md` report contains the numbers but not a visual summary. The dashboard makes the 22.9× token ratio and the decision-quality difference immediately legible.

**What it produces:** `assets/token_comparison.png` (109 KB, 1950×1200 px).

---

## 12. Run Instructions

### Prerequisites

- Python 3.10+
- [`uv`](https://docs.astral.sh/uv/) package manager (`pip` is not used)
- Anthropic API key

### Setup

```bash
# 1. Clone this repository
git clone <repo-url>
cd HW4

# 2. Install dependencies
uv sync

# 3. Configure secrets
cp .env-example .env
# Edit .env and set ANTHROPIC_API_KEY=your_key_here
```

### Run graph analysis

```bash
uv run python scripts/run_graph.py
# Produces: artifacts/graph.json, artifacts/graph.html, reports/GRAPHREPORT.md
```

### Run the full agent pipeline

```bash
# Graph-guided mode (default)
uv run python src/main.py

# Naive baseline mode
uv run python scripts/run_naive_baseline.py

# Graph-guided mode (explicit)
uv run python scripts/run_graph_guided.py
```

### Generate visualisations

```bash
uv run python scripts/generate_diagrams.py       # block_diagram.png, oop_diagram.png
uv run python scripts/generate_fix_diagram.py    # fix_diagram.png
uv run python scripts/generate_token_chart.py    # token_comparison.png
```

### Run tests

```bash
uv run pytest tests/ --cov=src --cov-report=term-missing
```

### Run linter

```bash
uv run ruff check src/ tests/
```

### Configuration

All settings in `config/setup.json` (no hard-coded values in source):

```json
{
  "version": "1.00",
  "selected_bug": "tqdm/1",
  "agent_framework": "langgraph",
  "mode": "graph_guided"
}
```

API rate limits in `config/rate_limits.json`. Secrets in `.env` (never committed).
