# PRD — AI Agent for Bug Detection
## Dedicated PRD: CrewAI / LangGraph Multi-Agent Workflow

**Version:** 1.00  
**Date:** 2026-06-12  
**Parent document:** `docs/PRD.md` — Task C  

---

## 1. Overview & Theoretical Background

### 1.1 Description

The AI agent component is a multi-agent pipeline (implemented using **LangGraph** or **CrewAI**) that investigates a selected bug in an unfamiliar Python codebase. The agent system operates graph-first: it reads the Grphify knowledge graph and Obsidian vault context before requesting any raw code file.

The multi-agent design assigns distinct responsibilities to three specialized agents, preventing the accumulation of context noise that would result from a single monolithic agent reading everything.

### 1.2 Theoretical Background

**"Lost in the Middle" Problem:**  
LLMs perform poorly on information buried in the middle of long contexts. When an agent reads a full codebase naively, critical bug-related information ends up in the middle of the context window, degrading reasoning quality. By contrast, graph-guided navigation ensures the agent only injects the most relevant, focused context — placing it at the start or end of each prompt.

**Attention Budget:**  
Self-attention is a fixed resource split across all tokens. More noise means less signal per relevant token. Each agent in the pipeline is designed to minimize token count while maximizing signal density.

**Context Rot:**  
Gradual quality decay from duplicates, distractors, and semantic noise — not a hard overflow. The multi-agent handoff pattern mitigates context rot by resetting the context at each agent boundary.

**Guided Retrieval Pattern:**  
Read small index first → select 2–3 relevant pages → answer. Never read the whole repository.

---

## 2. Specific Requirements

### 2.1 Agent 1 — Repo Navigator

| Attribute | Specification |
|---|---|
| Input | Bug ID from `config/setup.json`; target repository URL |
| Output | Local clone path of relevant codebase subset; file inventory |
| Responsibility | GitHub/repo navigation and code cloning |
| Constraint | MUST NOT clone entire repo if partial clone is sufficient |
| API calls | Through `ApiGatekeeper` only |

### 2.2 Agent 2 — Graph Analyst

| Attribute | Specification |
|---|---|
| Input | `artifacts/graph.json`, `obsidian/index.md`, `obsidian/hot.md` |
| Output | List of suspect nodes (file paths, function names, line numbers); confidence level per suspect |
| Responsibility | Graph analysis and bug localization |
| Constraint | MUST read `index.md` BEFORE fetching any raw code file; MUST use CONF step (EXTRACTED vs INFERRED edges) before concluding |
| Graph-first rule | Reads graph outputs first; only fetches specific code snippets for top-ranked suspects |

**Five-Step Inference Protocol (MUST follow):**
1. **OBS** — State only what the graph shows; do not interpret yet.
2. **REL** — Read edge type, direction, and label.
3. **CONF** — Distinguish EXTRACTED from INFERRED edges.
4. **CTX** — Check layer, community, tests, rationale.
5. **SRC** — Open source file to confirm, qualify, or refute the graph signal.

### 2.3 Agent 3 — Code Rewriter

| Attribute | Specification |
|---|---|
| Input | Suspect node list from Agent 2; specific code snippets (NOT full files) |
| Output | Proposed code fix (diff or replacement snippet); fix explanation |
| Responsibility | Code rewriting based on graph findings |
| Constraint | MUST fetch only specific functions/sections, never full files |

### 2.4 Orchestration Layer

- **Framework:** LangGraph preferred (per ADR-01); CrewAI accepted.
- **Workflow type:** Sequential pipeline — Agent 1 → Agent 2 → Agent 3.
- **Context handoff:** Each agent receives a structured, compacted context object — not raw conversation history.
- **Compaction:** Before each agent handoff, irrelevant context is summarized/discarded; critical rules moved to edges of the context.

---

## 3. Expected Input / Output

### 3.1 System Input
- `config/setup.json` — contains `selected_bug` ID and `target_repo`
- `artifacts/graph.json` — Grphify graph of target codebase
- `obsidian/index.md` and `obsidian/hot.md` — structured context

### 3.2 System Output
- `reports/buganalysis.md` — complete bug analysis report
- Modified code file(s) with the fix applied
- Updated Obsidian vault pages reflecting post-fix knowledge state
- Token count records for graph-guided mode (consumed by `token_tracker.py`)

---

## 4. Performance Metrics

| Metric | Target |
|---|---|
| Token count (graph-guided) | Measurably lower than naive baseline |
| Files read (graph-guided) | Fewer than naive baseline |
| Iterations to reach root cause | Fewer than naive baseline |
| Bug localization correctness | Agent reaches correct file/function |
| Fix correctness | Fix verified by test or manual review |

---

## 5. Constraints

- All LLM API calls MUST go through `ApiGatekeeper`.
- No business logic in CLI — only SDK calls.
- Context per agent call MUST be kept short — critical instructions at start or end.
- Agent MUST NOT read more than 2–3 code files per investigation run.
- Agent workflow MUST be explainable: role of each step documented.

---

## 6. Alternatives Considered

| Alternative | Reason not chosen |
|---|---|
| Single monolithic agent | Creates "Lost in the Middle" problem; harder to count tokens per step; harder to control reads |
| RAG (Retrieval-Augmented Generation) without graph | No structure on retrieval; would not prove graph advantage |
| Full codebase ingestion (naive baseline) | This IS the naive baseline — used only for comparison, not as the primary approach |

---

## 7. Success Criteria

- [ ] Three-agent pipeline runs end-to-end without errors.
- [ ] Agent 2 correctly identifies the bug location using only graph + Obsidian context.
- [ ] Agent 3 produces a correct code fix.
- [ ] Token count in graph-guided mode is provably lower than naive baseline.
- [ ] Agent workflow is documented clearly enough for an external reader to understand each step.

---

## 8. Test Scenarios

| Scenario | Expected behavior |
|---|---|
| Agent 2 receives `index.md` with no links | Raises informative error; does not proceed to raw code |
| LLM API rate limit hit | `ApiGatekeeper` queues the call; does not crash |
| Suspect node list is empty | Agent 2 reports "no suspects found" with confidence reasoning |
| Agent 3 receives a full-file path instead of a snippet | Rejects; requests specific lines only |
| Naive baseline run | Agent reads raw files; token counter records higher consumption |
| Graph-guided run | Agent reads graph + Obsidian first; token counter records lower consumption |
