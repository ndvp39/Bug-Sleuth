# TODO — Tasks Document
## BugSleuth: AI-Guided Bug Detection with Graph-Navigated Code Analysis

**Version:** 1.00  
**Date:** 2026-06-12  

**Status legend:** `[ ]` Not started | `[~]` In progress | `[x]` Done

---

## Phase 0 — Project Setup & Environment

**Milestone M0** — Environment ready, repo initialized

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 0.1 | Initialize project directory and `git init` | Both | Critical | [x] | Git repository exists with initial commit |
| 0.2 | Create `pyproject.toml` with project metadata and dependencies | Both | Critical | [x] | `uv sync` runs successfully; `uv.lock` committed |
| 0.3 | Create `.env-example` with all required placeholder keys | Both | Critical | [x] | File exists; `.env` is git-ignored |
| 0.4 | Create `.gitignore` (includes `.env`, `*.pem`, `*.key`, `credentials.json`) | Both | Critical | [x] | `.gitignore` committed |
| 0.5 | Set up Docker environment for BugsInPy target codebase | Both | Critical | [x] | Docker container runs BugsInPy without dependency errors |
| 0.6 | Select one specific small-to-medium bug from BugsInPy | Both | Critical | [x] | Bug ID documented in `config/setup.json` and `README.md` with justification |
| 0.7 | Create full project directory structure per `PLAN.md §5` | Both | Critical | [x] | All directories exist; `__init__.py` files present |
| 0.8 | Create `config/setup.json` (version 1.00) | Both | Critical | [x] | File valid JSON; version field present |
| 0.9 | Create `config/rate_limits.json` (version 1.00) | Both | Critical | [x] | File valid JSON; version field present |
| 0.10 | Create `config/logging_config.json` | Both | High | [x] | File valid JSON |
| 0.11 | Create `src/bugsleuth/shared/version.py` with version `1.00` | Both | Critical | [x] | `__version__ = "1.00"` defined |
| 0.12 | Create `src/bugsleuth/constants.py` | Both | High | [x] | All immutable constants defined here, not in source files |

---

## Phase 1 — Task A: Grphify & Obsidian Vault

**Milestone M1** — Graph outputs produced  
**Milestone M2** — Obsidian vault complete

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 1.1 | Install and configure Grphify | Both | Critical | [x] | Grphify-equivalent runs on target codebase without errors |
| 1.2 | Run Grphify on selected BugsInPy codebase | Both | Critical | [x] | `artifacts/graph.json` exists and is valid |
| 1.3 | Verify `artifacts/graph.html` is produced | Both | Critical | [x] | HTML file opens in browser and shows graph |
| 1.4 | Write `reports/GRAPHREPORT.md` | Both | Critical | [x] | Report describes graph structure, communities, hub nodes, bridge nodes, God Nodes |
| 1.5 | Create `obsidian/index.md` — central entry point | Both | Critical | [x] | Describes system structure; links to all major pages; agent-navigable |
| 1.6 | Create `obsidian/hot.md` — focused context for bug area | Both | Critical | [x] | Covers the specific code area of the selected bug; links to suspect pages |
| 1.7 | Create additional Obsidian pages for key components | Both | High | [x] | At least 3 additional pages; every page links to related pages (Wikipedia-style) |
| 1.8 | Verify all Obsidian pages are interlinked (no orphan pages) | Both | High | [x] | Every page has at least one inbound and one outbound link |
| 1.9 | Task F extension for Task A (original extension) | Both | Medium | [x] | One original extension documented and implemented (e.g., auto-generate `hot.md` from `graph.json` + `git diff`) |

---

## Phase 2 — Task B: Reverse Engineering

**Milestone M3** — Both diagrams completed

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 2.1 | Produce Architectural Block Diagram of target codebase | Both | Critical | [x] | Diagram shows major components and data/control flow; saved to `assets/block_diagram.png` |
| 2.2 | Produce OOP Diagram of target codebase | Both | Critical | [x] | Diagram shows classes, modules, composition, inheritance, usage relationships; saved to `assets/oop_diagram.png` |
| 2.3 | Document reverse engineering process in Obsidian vault | Both | High | [x] | At least one Obsidian page describes how the diagrams were derived |
| 2.4 | Address research questions 1–4 in documentation | Both | High | [x] | All four questions answered with evidence from the code graph |
| 2.5 | Task F extension for Task B (original extension) | Both | Medium | [x] | One original extension documented (e.g., orphan component detection) |

---

## Phase 3 — Task C: AI Agent Implementation

**Milestone M4** — Agent built and running

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 3.1 | Implement `src/bugsleuth/shared/gatekeeper.py` (ApiGatekeeper) | Both | Critical | [x] | All external API calls go through gatekeeper; rate limits enforced; queue on overflow |
| 3.2 | Implement `src/bugsleuth/shared/config.py` (ConfigManager) | Both | Critical | [x] | Loads from `config/setup.json` and `config/rate_limits.json`; validates version compatibility |
| 3.3 | Implement Agent 1 — `agent_navigator.py` (repo navigation) | Both | Critical | [x] | Clones or accesses repo; lists files; selects bug scope |
| 3.4 | Implement Agent 2 — `agent_analyst.py` (graph analysis) | Both | Critical | [x] | Reads `index.md` → selects suspect pages → reads `hot.md` → identifies suspect nodes |
| 3.5 | Implement Agent 3 — `agent_rewriter.py` (code rewriting) | Both | Critical | [x] | Fetches only suspect snippets; proposes fix; does NOT read entire codebase |
| 3.6 | Implement `src/bugsleuth/sdk/sdk.py` (SDK layer) | Both | Critical | [x] | All agent operations callable through SDK; no business logic in CLI |
| 3.7 | Implement `src/bugsleuth/services/graph_service.py` | Both | High | [x] | Parses `graph.json`; extracts node/edge info; identifies hub, bridge, God Nodes |
| 3.8 | Implement `src/bugsleuth/services/obsidian_service.py` | Both | High | [x] | Reads/writes Obsidian vault pages; resolves internal links |
| 3.9 | Implement LangGraph or CrewAI workflow orchestration | Both | Critical | [x] | Three-agent pipeline runs end-to-end in graph-guided mode |
| 3.10 | Document agent workflow (role of each step/sub-agent) | Both | High | [x] | Workflow documented in `README.md` and/or dedicated Obsidian page |
| 3.11 | Document context-compression mechanisms | Both | High | [x] | Compaction strategy described; explains how context is kept short |
| 3.12 | Write unit tests for all agents and services (TDD) | Both | Critical | [x] | Tests written before/alongside implementation; ≥85% coverage |
| 3.13 | Task F extension for Task C (original extension) | Both | Medium | [x] | One original extension documented (e.g., rank suspect nodes by centrality) |

---

## Phase 4 — Task D: Code Fix

**Milestone M5** — Bug fixed and verified

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 4.1 | Locate the bug using Agent 2's graph-guided analysis | Both | Critical | [x] | Specific file, function, and line number identified |
| 4.2 | Document the bug: what the problem is and why it occurs | Both | Critical | [x] | Written in `reports/buganalysis.md` |
| 4.3 | Implement the code fix (Agent 3 or manual) | Both | Critical | [x] | Fix applied in the target codebase |
| 4.4 | Verify the fix (test, run, or other proof) | Both | Critical | [x] | Verification method and output documented in `reports/buganalysis.md` |
| 4.5 | Document before/after code change (diff) | Both | Critical | [x] | Before/after code shown clearly in bug report |
| 4.6 | Update Obsidian vault to reflect post-fix knowledge state | Both | High | [x] | `hot.md` and relevant pages updated; new links reflect changed understanding |
| 4.7 | Document before/after knowledge state (Obsidian changes) | Both | High | [x] | List of added/updated pages and links documented in bug report |
| 4.8 | Address research questions 5 in documentation | Both | High | [x] | Root cause and investigation steps answered with evidence |
| 4.9 | Task F extension for Task D (original extension) | Both | Medium | [x] | One original extension (e.g., architecture before/after comparison diagram) |

---

## Phase 5 — Task E: Token Efficiency Proof

**Milestone M6** — Token comparison report with numbers

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 5.1 | Implement `src/bugsleuth/services/token_tracker.py` | Both | Critical | [x] | Counts tokens per LLM call; accumulates per run mode |
| 5.2 | Run **naive baseline** mode (agent reads raw files without graph guidance) | Both | Critical | [x] | Naive run completed; tokens, files read, iterations recorded |
| 5.3 | Run **graph-guided** mode (agent uses Grphify outputs + Obsidian) | Both | Critical | [x] | Graph-guided run completed; tokens, files read, iterations recorded |
| 5.4 | Write `reports/tokencomparison.md` with quantitative comparison | Both | Critical | [x] | Report includes: tokens consumed, files/units read, iterations, speed/quality comparison |
| 5.5 | Address research questions 6 and 7 in documentation | Both | High | [x] | Advantage of graph navigation and token savings answered with numbers |
| 5.6 | Task F extension for Task E (original extension) | Both | Medium | [x] | Token Efficiency Dashboard (4-panel chart: tokens/agent, files read, compression layers, decision matrix) — `assets/token_comparison.png` |

---

## Phase 6 — Task F: Original Extensions Summary

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 6.1 | Compile all original extensions into a dedicated section in `README.md` | Both | High | [x] | Section 11 of README.md: all 5 extensions (F/A–F/E) described with what/why/produces |
| 6.2 | Address research question 8 in documentation | Both | High | [x] | RQ8 answered in `obsidian/research_questions.md` — 5 implemented extensions documented + 6 future improvements |

---

## Phase 7 — Quality Assurance & Code Standards

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 7.1 | Verify all code files ≤ 150 lines of code | Both | Critical | [x] | All files ≤ 150 code lines; generate_diagrams.py (336→20) and run_analysis.py (166→70) split into helper modules |
| 7.2 | Run `ruff check` — zero violations | Both | Critical | [x] | `uv run ruff check` exits with 0 errors |
| 7.3 | Run `uv run pytest --cov` — coverage ≥ 85% | Both | Critical | [x] | Coverage report shows ≥ 85%; build does not fail |
| 7.4 | Verify no hard-coded values in source files | Both | Critical | [x] | All configurable values come from `config/` files |
| 7.5 | Verify no secrets in source files | Both | Critical | [x] | Automated scan + manual review pass |
| 7.6 | Verify all `__init__.py` files exist and export public interfaces | Both | High | [x] | Every subdirectory has `__init__.py` |
| 7.7 | Verify `uv.lock` is up to date and committed | Both | Critical | [x] | `uv lock` runs without changes after final dependency update |

---

## Phase 8 — Documentation & Submission

**Milestone M7** — Extensions documented  
**Milestone M8** — Submission ready

| # | Task | Owner | Priority | Status | Definition of Done |
|---|---|---|---|---|---|
| 8.1 | Write complete `README.md` with all 12 required sections | Both | Critical | [ ] | All sections present; visual elements included (screenshots, diagrams) |
| 8.2 | Add screenshots, block diagrams, OOP diagrams, flow diagrams to `README.md` | Both | Critical | [ ] | At least one visual per major section |
| 8.3 | Write prompts book — log of significant prompts used | Both | High | [ ] | Prompts book file exists; significant prompts documented with context and goal |
| 8.4 | Final review: deliverables checklist from `PRD.md §8` | Both | Critical | [ ] | Every checkbox in the deliverables checklist is verified |
| 8.5 | Push complete repository to GitHub | Both | Critical | [ ] | All files committed and pushed; GitHub URL ready for submission |
