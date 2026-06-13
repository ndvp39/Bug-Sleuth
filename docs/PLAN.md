# PLAN — Architecture & Design Document
## BugSleuth: AI-Guided Bug Detection with Graph-Navigated Code Analysis

**Version:** 1.00  
**Date:** 2026-06-12  

---

## 1. System Architecture Overview

The system is organized in three conceptual layers as defined in PROJECT.md:

| Layer | Role |
|---|---|
| Files (raw input) | Code, documents — all raw data from the target repo (BugsInPy) |
| Grphify | Scans files, detects relationships, builds the structured knowledge graph |
| Obsidian | Displays and navigates the graph — usable by both humans and AI agents |

On top of these three layers sits the **AI Agent System** (CrewAI or LangGraph), which navigates the knowledge graph before touching raw code, guided by the SDK layer.

---

## 2. C4 Model

### 2.1 Level 1 — System Context

```
+------------------+         +-------------------+
|   Developer      |-------->|  BugSleuth Bug Detection|
|   (Pair team)    |         |  System            |
+------------------+         +--------+----------+
                                       |
              +------------------------+------------------------+
              |                        |                        |
     +--------+--------+    +----------+-------+    +----------+-------+
     | BugsInPy Repo   |    | LLM API           |    | Grphify Tool     |
     | (GitHub)        |    | (Claude/other)    |    | (graph builder)  |
     +-----------------+    +-------------------+    +------------------+
```

**Actors:**
- **Developer (pair):** configures, runs, and evaluates the system.
- **BugsInPy Repo:** external GitHub repository — the codebase under investigation.
- **LLM API:** external API providing language model inference for the agents.
- **Grphify Tool:** external tool that scans files and produces `graph.json`, `graph.html`.

### 2.2 Level 2 — Container Diagram

```
BugSleuth System
+---------------------------------------------------------------+
|                                                               |
|  +-------------------+    +------------------------------+   |
|  |  SDK Layer        |    |  Grphify Runner Container    |   |
|  |  (sdk.py)         |    |  - scans target codebase     |   |
|  |  Single entry pt  |    |  - produces graph.json       |   |
|  |  for all logic    |    |  - produces graph.html       |   |
|  +--------+----------+    +------------+-----------------+   |
|           |                            |                      |
|  +--------+----------+    +------------+-----------------+   |
|  |  Agent System     |    |  Obsidian Vault Container    |   |
|  |  (CrewAI/         |    |  - index.md                  |   |
|  |   LangGraph)      |    |  - hot.md                    |   |
|  |  - Agent 1        |    |  - interlinked .md pages     |   |
|  |  - Agent 2        |    +------------------------------+   |
|  |  - Agent 3        |                                        |
|  +--------+----------+    +------------------------------+   |
|           |               |  Token Tracker Container     |   |
|  +--------+----------+    |  - counts tokens per mode    |   |
|  |  API Gatekeeper   |    |  - produces comparison       |   |
|  |  (gatekeeper.py)  |    |    report                    |   |
|  |  Rate limit +     |    +------------------------------+   |
|  |  queue + retry    |                                        |
|  +-------------------+                                        |
+---------------------------------------------------------------+
```

### 2.3 Level 3 — Component Diagram (Agent System)

```
Agent System (CrewAI / LangGraph)
+------------------------------------------------------+
|                                                      |
|  +------------------+                               |
|  |  Agent 1         |  Repo Navigator               |
|  |  - Clone repo    |  Responsibility: GitHub/repo  |
|  |  - List files    |  navigation and code cloning  |
|  |  - Select bug    |                               |
|  +--------+---------+                               |
|           |                                          |
|           v                                          |
|  +------------------+                               |
|  |  Agent 2         |  Graph Analyst                |
|  |  - Read graph.   |  Responsibility: Graph        |
|  |    json/index.md |  analysis and bug             |
|  |  - Read hot.md   |  localization                 |
|  |  - Identify      |                               |
|  |    suspect nodes |                               |
|  +--------+---------+                               |
|           |                                          |
|           v                                          |
|  +------------------+                               |
|  |  Agent 3         |  Code Rewriter                |
|  |  - Fetch only    |  Responsibility: Code         |
|  |    suspect       |  rewriting based on graph     |
|  |    snippets      |  findings                     |
|  |  - Apply fix     |                               |
|  |  - Verify fix    |                               |
|  +------------------+                               |
|                                                      |
+------------------------------------------------------+
```

### 2.4 Level 4 — Code (Key Modules)

| Module | Location | Responsibility |
|---|---|---|
| `sdk.py` | `src/bugsleuth/sdk/sdk.py` | Single entry point for all business logic |
| `gatekeeper.py` | `src/bugsleuth/shared/gatekeeper.py` | Centralized API call manager, rate limiting, queue |
| `config.py` | `src/bugsleuth/shared/config.py` | Configuration loader — reads from `config/` |
| `version.py` | `src/bugsleuth/shared/version.py` | Version tracking (initial: `1.00`) |
| `constants.py` | `src/bugsleuth/constants.py` | Immutable project constants |
| `agent_navigator.py` | `src/bugsleuth/agents/` | Agent 1 implementation |
| `agent_analyst.py` | `src/bugsleuth/agents/` | Agent 2 implementation |
| `agent_rewriter.py` | `src/bugsleuth/agents/` | Agent 3 implementation |
| `graph_service.py` | `src/bugsleuth/services/` | Grphify integration and graph parsing |
| `obsidian_service.py` | `src/bugsleuth/services/` | Obsidian vault read/write operations |
| `token_tracker.py` | `src/bugsleuth/services/` | Token counting and efficiency reporting |

---

## 3. SDK Architecture

Per SOFTWARE_PROJECT_GUIDELINES.md §3.1, all business logic MUST be reachable through the SDK layer. No business logic in CLI layers — those layers ONLY delegate to the SDK.

```
External Consumers (CLI / scripts / tests)
        |
        v
   +---------+
   |   SDK   |   <-- Single entry point for ALL logic
   +----+----+
        |
        v
   +--------------------------------------------+
   |   Domain Services                          |
   |   graph_service, obsidian_service,         |
   |   token_tracker, agent orchestration       |
   +----+---------------------------------------+
        |
        v
   +-------------------------------------------------+
   |   Infrastructure                                |
   |   ApiGatekeeper, config loader, file I/O,       |
   |   LLM API calls, Grphify subprocess calls       |
   +-------------------------------------------------+
```

---

## 4. API Gatekeeper Design

Per SOFTWARE_PROJECT_GUIDELINES.md §4.1, ALL external API calls (LLM API, GitHub API) MUST go through the centralized `ApiGatekeeper`.

```python
class ApiGatekeeper:
    """Centralized API call manager — all external calls pass through here."""

    def __init__(self, config: RateLimitConfig): ...
    def execute(self, api_call, *args, **kwargs): ...
    def get_queue_status(self) -> QueueStatus: ...
```

**Behavior:**
- Rate limits enforced before every call (loaded from `config/rate_limits.json`).
- Overflow goes to a FIFO queue — never dropped or rejected.
- Queue depth and backpressure signal defined in config.
- Every call is logged for monitoring and token counting.

---

## 5. Project Directory Layout

```
project-root/
├── src/
│   └── ex04/
│       ├── __init__.py
│       ├── sdk/
│       │   └── sdk.py
│       ├── agents/
│       │   ├── __init__.py
│       │   ├── agent_navigator.py      # Agent 1: repo navigation
│       │   ├── agent_analyst.py        # Agent 2: graph analysis
│       │   └── agent_rewriter.py       # Agent 3: code rewriting
│       ├── services/
│       │   ├── __init__.py
│       │   ├── graph_service.py        # Grphify integration
│       │   ├── obsidian_service.py     # Obsidian vault operations
│       │   └── token_tracker.py        # Token counting & reporting
│       ├── shared/
│       │   ├── __init__.py
│       │   ├── gatekeeper.py           # API gatekeeper
│       │   ├── config.py               # Configuration manager
│       │   └── version.py              # Version tracking
│       └── constants.py
├── src/main.py
├── tests/
│   ├── unit/
│   │   └── test_ex04/
│   │       ├── test_sdk.py
│   │       ├── test_gatekeeper.py
│   │       ├── test_graph_service.py
│   │       ├── test_obsidian_service.py
│   │       ├── test_token_tracker.py
│   │       ├── test_agent_navigator.py
│   │       ├── test_agent_analyst.py
│   │       └── test_agent_rewriter.py
│   ├── integration/
│   │   ├── test_agent_workflow.py
│   │   └── test_token_comparison.py
│   └── conftest.py
├── docs/
│   ├── PRD.md
│   ├── PLAN.md
│   ├── TODO.md
│   ├── PRD_ai_agent.md
│   ├── PRD_graph_analysis.md
│   └── PRD_token_efficiency.md
├── obsidian/
│   ├── index.md
│   ├── hot.md
│   └── [additional linked pages]
├── reports/
│   ├── GRAPHREPORT.md
│   ├── buganalysis.md
│   └── tokencomparison.md
├── artifacts/
│   ├── graph.json
│   └── graph.html
├── assets/
│   ├── block_diagram.png
│   └── oop_diagram.png
├── data/
│   └── [target codebase clone]
├── config/
│   ├── setup.json
│   ├── rate_limits.json
│   └── logging_config.json
├── notebooks/
│   └── analysis.ipynb
├── README.md
├── pyproject.toml
├── uv.lock
├── .env-example
└── .gitignore
```

---

## 6. Data Flow

```
1. Developer selects one bug from BugsInPy
         |
         v
2. Agent 1 clones the relevant codebase into data/
         |
         v
3. Grphify runs on data/ → artifacts/graph.json + graph.html + reports/GRAPHREPORT.md
         |
         v
4. Developer / Agent 2 builds obsidian/index.md and obsidian/hot.md from graph.json
         |
         v
5. Agent 2 reads index.md → selects 2-3 suspect pages → reads hot.md
         |
         v
6. Agent 2 fetches only suspect code snippets (NOT the full codebase)
         |
         v
7. Agent 3 applies the fix to the identified code location
         |
         v
8. Token Tracker records tokens for both naive baseline and graph-guided runs
         |
         v
9. reports/tokencomparison.md is generated with numbers
         |
         v
10. reports/buganalysis.md documents root cause, fix, and before/after state
```

---

## 7. Architectural Decision Records (ADRs)

### ADR-01: Agent Framework — LangGraph vs. CrewAI

| | LangGraph | CrewAI |
|---|---|---|
| Loop control | Explicit, fine-grained | Higher-level abstraction |
| Token control | Easier on free-tier; easier to count steps | More automatic orchestration |
| Debugging | More transparent | Less transparent |
| Recommendation | **Preferred if on free-tier** (per PROJECT.md) | Acceptable alternative |

**Decision:** Default to **LangGraph** for better control over token reads and steps. CrewAI may be used if the team prefers its abstraction level.  
**Rationale:** PROJECT.md explicitly states "Prefer LangGraph if working with free-tier accounts — easier to control the number of reads and steps."

---

### ADR-02: Target Repository — BugsInPy vs. Simpler Alternative

| | BugsInPy | Simpler alternative |
|---|---|---|
| Real-world bugs | Yes — actual production bugs | May be synthetic |
| Environment complexity | High — requires Docker/venv isolation | Low |
| Grading impact | None (per PROJECT.md) | None |
| Risk | Environment setup failures | Minimal |

**Decision:** Attempt **BugsInPy** first within Docker. If environment setup becomes a blocker, switch to a simpler repository with a written justification in `README.md`.  
**Rationale:** PROJECT.md explicitly states "Do not waste time on dependency issues — switch to a simpler repo if setup becomes a blocker. Repository choice does not affect grading."

---

### ADR-03: Execution Environment — Docker vs. Plain virtualenv

| | Docker | Plain virtualenv (uv) |
|---|---|---|
| Isolation | Full OS-level isolation | Python-level only |
| Dependency conflicts | Fully contained | May conflict with host |
| Setup overhead | Higher initial setup | Lower |
| Recommendation (per PROJECT.md) | **Recommended** | Fallback |

**Decision:** Use **Docker** for running the BugsInPy target codebase. Use `uv` for the BugSleuth project itself.  
**Rationale:** PROJECT.md states "Docker is recommended" for BugsInPy. SOFTWARE_PROJECT_GUIDELINES.md mandates `uv` for the project's own Python environment.

---

### ADR-04: Agent Graph-First Principle

**Decision:** Agents MUST read `graph.json` / `index.md` / `hot.md` BEFORE fetching any raw code file.  
**Rationale:** This is the core assignment principle. It is also the source of the token savings that must be proven. Violating this principle invalidates Task E.

---

## 8. Interface & API Contracts

### 8.1 SDK Public Interface (sketch)

```python
class BugSleuthSDK:
    def run_grphify(self, target_dir: str) -> GraphResult: ...
    def build_obsidian_vault(self, graph_result: GraphResult) -> VaultResult: ...
    def run_agent_workflow(self, mode: str) -> AgentResult: ...
        # mode: "naive" | "graph_guided"
    def get_token_report(self) -> TokenReport: ...
    def get_bug_report(self) -> BugReport: ...
```

### 8.2 Configuration Schema (`config/setup.json`)

```json
{
  "version": "1.00",
  "target_repo": "soarsmu/BugsInPy",
  "selected_bug": "<bug_id>",
  "agent_framework": "langgraph",
  "obsidian_vault_path": "obsidian/",
  "artifacts_path": "artifacts/",
  "reports_path": "reports/",
  "data_path": "data/"
}
```

### 8.3 Rate Limits Configuration (`config/rate_limits.json`)

```json
{
  "rate_limits": {
    "version": "1.00",
    "services": {
      "default": {
        "requests_per_minute": 30,
        "requests_per_hour": 500,
        "concurrent_max": 5,
        "retry_after_seconds": 30,
        "max_retries": 3
      },
      "llm_api": {
        "requests_per_minute": 10,
        "requests_per_hour": 200,
        "concurrent_max": 2,
        "retry_after_seconds": 60,
        "max_retries": 3
      }
    }
  }
}
```

---

## 9. Security & Configuration

- All API keys (LLM API, GitHub token) via environment variables only: `os.environ.get("API_KEY")`.
- `.env-example` committed with placeholder values; `.env` git-ignored.
- No secrets in source code or configuration files.
- `.gitignore` MUST include: `.env`, `*.pem`, `*.key`, `credentials.json`.

---

## 10. Testing Strategy

- **TDD (RED → GREEN → REFACTOR):** tests written before or alongside implementation.
- **Unit tests:** every public function in every module has at least one test (happy path + error case).
- **Integration tests:** agent workflow end-to-end; token comparison pipeline.
- **Coverage:** ≥ 85% (enforced via `pytest --cov`; fails below threshold).
- **Mock all external dependencies:** LLM API, GitHub, file I/O in unit tests.
- **Test files obey 150-line rule.**
- Shared fixtures in `tests/conftest.py`.

---

## 11. Parallelism Design

- Agent workflow steps that are independent (e.g., reading multiple Obsidian pages) MAY use multithreading (I/O-bound).
- Token tracking runs concurrently with agent execution using thread-safe `queue.Queue`.
- Shared state (token counters) protected with locks.
- No multiprocessing needed — all tasks are I/O-bound (LLM calls, file reads).
