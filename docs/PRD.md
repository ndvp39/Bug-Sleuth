# PRD — Product Requirements Document
## BugSleuth: AI-Guided Bug Detection with Graph-Navigated Code Analysis

**Version:** 1.00  
**Date:** 2026-06-12  
**Course:** MSC AI Agents  
**Assignment:** HW4 / EX04 (BugSleuth)  
**Team size:** Pairs  

---

## 1. Project Overview & Context

This project is a course assignment (BugSleuth) requiring the exploration of an unfamiliar Python codebase, its analysis using **Grphify** to produce a graph representation, documentation of findings in an **Obsidian vault**, and the deployment of a **CrewAI or LangGraph-based AI agent** to locate, explain, and fix a real bug — all while demonstrating measurable token efficiency compared to naive (unguided) approaches.

The work must be submitted as a full GitHub repository and is executed in pairs.

### 1.1 Assigned Repository

**Repository:** `soarsmu/BugsInPy`  
**Context:** Contains real-world bugs from actual, complex Python projects.  
**Scope constraint:** One specific, small-to-medium bug is selected — the entire repository is not investigated.

> If BugsInPy environment setup becomes a blocker, a simpler repository may be substituted. Repository choice does not affect grading; what matters is what was learned and produced.

### 1.2 Grounding Philosophy

The entire project is grounded in three lecture principles:

| Principle | Description |
|---|---|
| "Lost in the Middle" | LLMs perform poorly on information buried in the middle of long contexts. Keep prompts short; place critical instructions at the start or end. |
| Graph-guided navigation | A code graph + `index.md` + `hot.md` replaces blind file reading. The agent reads the map first, then fetches only the relevant code. |
| Token efficiency as a first-class metric | Token consumption must be measured and proven to be lower with graph-guided navigation than with naive full-file reading. |

---

## 2. Target Audience

| Stakeholder | Role |
|---|---|
| MSC students (pairs) | Primary executors of all tasks |
| Course instructor (Dr. Yoram Segal) | Reviewer and grader |
| AI agents | Consumers of the structured context (Obsidian vault, graph outputs) |

---

## 3. Research Questions

The following research questions MUST be explicitly addressed in documentation, reports, and Obsidian pages:

1. What is the actual runtime architecture of the project, and what was non-obvious at first glance?
2. Which components, modules, classes, or functions are most central to the system?
3. Where are the God Nodes — points of mixed responsibility or excessive complexity?
4. How can architectural block diagrams and OOP summaries be extracted from the code even when original documentation is sparse or absent?
5. How was the bug identified, what was the root cause, and what steps led to it?
6. What was the advantage of graph-based navigation and Obsidian over linear file reading?
7. How did graph-guided agent usage save tokens or reduce unnecessary code reads?
8. What improvements, extensions, or additional agent mechanisms would be added next?

---

## 4. Measurable Goals & KPIs

| Goal | KPI | Acceptance Criterion |
|---|---|---|
| Token efficiency proof | Token count: naive vs. graph-guided | Graph-guided mode consumes measurably fewer tokens |
| Bug fix | Bug identified, root cause explained, fix applied | Before/after code change is clear and verified |
| Obsidian vault | Number of interlinked pages; navigation depth | At minimum: `index.md`, `hot.md`, and additional linked pages |
| Architectural understanding | Two diagrams produced | Block diagram + OOP diagram reflect genuine engineering understanding |
| Agent correctness | Bug located and explained by agent | Agent reaches the correct file/function/root cause |
| Token comparison report | Quantitative report with numbers | Report includes tokens consumed, files read, iterations, speed/quality |

---

## 5. Functional Requirements

### 5.1 Task A — Grphify Graph Representation and Obsidian Documentation

- Run **Grphify** on the selected codebase to produce:
  - `artifacts/graph.json`
  - `artifacts/graph.html`
  - `reports/GRAPHREPORT.md`
- Build a structured **Obsidian vault** (`obsidian/`) that functions as an active knowledge space — not just a file dump.

**Minimum vault contents:**

| File | Purpose |
|---|---|
| `obsidian/index.md` | Central entry point describing system structure and primary navigation paths |
| `obsidian/hot.md` | Focused context page for the critical area under bug investigation |
| Additional `.md` pages | Document key components, investigation findings, major suspects, and the fix process |

- Every page MUST link to related pages (Wikipedia-style navigation, not a folder of notes).

### 5.2 Task B — Reverse Engineering

- Perform full reverse engineering of the selected codebase.
- Extract and present at minimum **two architectural visualizations**:

| Diagram | What it shows |
|---|---|
| Architectural Block Diagram | Major system components and data/control flow between them |
| OOP Diagram | Classes, modules, composition, inheritance, usage relationships, and relevant design patterns |

- A file tree or directory listing does NOT satisfy this requirement. Diagrams must reflect genuine engineering understanding of the system.

### 5.3 Task C — AI Agent for Bug Detection

- Build and run a **CrewAI or LangGraph agent** to investigate, locate, explain, and fix the bug.
- **Agent behavior requirements:**
  - The agent MUST operate graph-first: rely on Grphify outputs and Obsidian pages before requesting raw code files.
  - Only fetch specific code snippets after the context is structured.
  - Explain: how the agent workflow is constructed, the role of each step or sub-agent, and what context-compression mechanisms were built to preserve efficiency.
- **Multi-agent design is preferred** over a single monolithic agent.

**Suggested agent specializations:**

| Agent | Responsibility |
|---|---|
| Agent 1 | GitHub/repo navigation and code cloning |
| Agent 2 | Graph analysis and bug localization |
| Agent 3 | Code rewriting based on graph findings |

### 5.4 Task D — Code Fix

- Implement a real fix in the code after locating the bug.
- Clearly present:
  - What the problem was
  - Why it occurred
  - What change was made
  - How the fix was verified
- Present a **before/after knowledge state**: which Obsidian pages, nodes, or links were added or updated after the fix, and how architectural understanding changed.

### 5.5 Task E — Token Efficiency Proof

- Run and compare two workflow modes:

| Mode | Description |
|---|---|
| Naive baseline | Agent reads many raw files without focused context or graph guidance |
| Graph-guided | Agent operates via Grphify outputs, `index.md`, `hot.md`, and Obsidian pages |

- **Report MUST include at minimum:**
  - Number of tokens consumed in each mode
  - Number of files or textual units read
  - Number of iterations or reasoning loops
  - Speed or quality of reaching root cause and fix

### 5.6 Task F — Original Extensions

- Every section of the work requires **at least one original extension** beyond the minimum requirements.
- Examples (not exhaustive, from PROJECT.md):
  - Rank suspect nodes by centrality or proximity to failing tests
  - Auto-generate `hot.md` dynamically from `graph.json` and `git diff`
  - Identify orphan components and auto-generate documentation for them
  - Detect hidden or ambiguous dependencies and propose refactoring
  - Compare architecture before/after fix using graphs or diagrams
  - Generate an impact report: "what breaks if this function/class is modified?"

---

## 6. Non-Functional Requirements

| Category | Requirement |
|---|---|
| Environment isolation | BugsInPy MUST be operated in an isolated virtual environment or Docker container |
| Scope | One specific, small-to-medium bug — not the entire repository |
| Code quality | Per SOFTWARE_PROJECT_GUIDELINES.md (Dr. Yoram Segal, v3.00) |
| File size | Every code file ≤ 150 lines of code |
| Test coverage | ≥ 85% |
| Linting | Zero `ruff check` violations |
| Package manager | Only `uv` (pip is FORBIDDEN) |
| Secrets | No API keys or secrets in source code; use `.env` + `.env-example` |
| Configuration | All configurable values from config files, not hard-coded in source |
| API calls | All external API calls through centralized `ApiGatekeeper` |
| SDK architecture | All business logic reachable through the SDK layer |

---

## 7. Assumptions, Dependencies & Constraints

### 7.1 Assumptions
- The team has access to an LLM API (Claude or equivalent) with sufficient quota.
- Docker is available for isolated BugsInPy execution.
- Grphify is installable and functional on the development environment.
- Obsidian is available for vault viewing and editing.

### 7.2 Dependencies
- `soarsmu/BugsInPy` GitHub repository
- Grphify tool (graph generation)
- Obsidian (vault navigation)
- CrewAI or LangGraph Python library
- LLM API (Claude Sonnet 4.6 recommended)
- `uv` package manager

### 7.3 Constraints
- Work is done in pairs — no solo or larger-group submissions.
- One bug, one repository focus.
- Must submit as a GitHub repository.
- If BugsInPy causes unresolvable environment issues, a simpler repository may be substituted with justification in `README.md`.

### 7.4 Out of Scope
- Fixing the entire BugsInPy repository or multiple bugs simultaneously.
- Production deployment of the agent system.
- Building a general-purpose bug-detection product.
- Any bugs not selected as the single focus bug.

---

## 8. Deliverables Checklist

| Deliverable | Location | Required |
|---|---|---|
| Full Python solution code | `src/` | Yes |
| Agent workflow implementation (CrewAI or LangGraph) | `src/agents/` | Yes |
| Grphify outputs: `graph.json`, `graph.html`, `GRAPHREPORT.md` | `artifacts/`, `reports/` | Yes |
| Complete Obsidian vault with `index.md` and `hot.md` | `obsidian/` | Yes |
| Bug analysis report | `reports/buganalysis.md` | Yes |
| Token comparison report (with numbers) | `reports/tokencomparison.md` | Yes |
| Architectural block diagram | `docs/` or `assets/` | Yes |
| OOP diagram | `docs/` or `assets/` | Yes |
| Before/after proof (code fix + knowledge state) | `reports/` | Yes |
| Documentation of original ideas and extensions | `reports/` or `docs/` | Yes |
| `README.md` (rich, external-reader quality) | project root | Yes |

---

## 9. Timeline & Milestones

| Milestone | Description | Status |
|---|---|---|
| M0 — Setup | Environment, repo clone, uv setup, Docker | Not started |
| M1 — Graph generation | Grphify runs; graph.json, graph.html, GRAPHREPORT.md produced | Not started |
| M2 — Obsidian vault | index.md, hot.md, and supporting pages created and interlinked | Not started |
| M3 — Reverse engineering | Block diagram and OOP diagram completed | Not started |
| M4 — Agent built | CrewAI/LangGraph agent implemented with 3-agent specialization | Not started |
| M5 — Bug located & fixed | Agent locates bug; fix implemented and verified | Not started |
| M6 — Token comparison | Naive and graph-guided runs completed; report with numbers | Not started |
| M7 — Extensions | At least one original extension per section documented | Not started |
| M8 — Submission | README complete; GitHub repo submitted | Not started |

---

## 10. README Requirements

The `README.md` MUST be a core deliverable — rich, clear, and readable to an external reader.

**Required sections:**
1. Repository description — which repo was chosen and why
2. Bug description — what problem was investigated
3. Research questions — the questions that guided the work
4. Architecture overview — as extracted from the code
5. Agent workflow description — how it was built
6. Grphify and Obsidian usage — how they were used and why
7. Reverse engineering walkthrough — the process
8. Bug report — root cause, fix, and verification
9. Before/after comparison — knowledge state and code
10. Token efficiency comparison — with numbers
11. Extensions and original ideas — what the group added
12. Run instructions — clear, step-by-step

**Required visual elements:** screenshots, graphs, block diagrams, OOP diagrams, flow diagrams.
