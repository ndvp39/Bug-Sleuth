EX04 — Complete Project Brief for Claude Sonnet
Assignment Overview

You are tasked with exploring an unfamiliar Python codebase, analyzing it using Grphify to produce a graph representation, documenting findings in an Obsidian vault, and deploying a CrewAI or LangGraph-based AI agent to locate, explain, and fix bugs — all while demonstrating measurable token efficiency compared to naive approaches.

The assignment must be submitted as a full GitHub repository and executed in pairs.

Core Philosophy

The work is grounded in three lecture principles:

"Lost in the Middle" — LLMs perform poorly on information buried in the middle of long contexts. Keep prompts short; place critical instructions at the start or end.
Graph-guided navigation — A code graph + index.md + hot.md replaces blind file reading. The agent reads the map first, then fetches only the relevant code.
Token efficiency as a first-class metric — You must measure and prove that graph-guided work consumes fewer tokens than naive full-file reading.

Base Repository Selection & Environment Rules
**Assigned Repository:** `soarsmu/BugsInPy`
* **Context:** This repository contains real-world bugs from actual, complex Python projects. 
* **CRITICAL - Environment Setup:** Because these are real production bugs, you **MUST** operate within an isolated virtual environment or a Docker container. Do not waste execution time resolving global dependency conflicts.
* **Scope Constraint:** Choose **one specific, small-to-medium bug** from the repository to investigate. Do not attempt to reverse-engineer or fix the entire repository at once.

Important: If you choose BugsInPy, work inside a properly configured virtual environment (Docker recommended). Do not waste time on dependency issues — switch to a simpler repo if setup becomes a blocker. Repository choice does not affect grading; what matters is what you learned and produced.

Your README.md must include the chosen repository name and a brief justification for why it fits the assignment goals.

Research Questions

Address each of the following explicitly in your documentation, reports, and Obsidian pages:

What is the actual runtime architecture of the project, and what was non-obvious at first glance?
Which components, modules, classes, or functions are most central to the system?
Where are the God Nodes — points of mixed responsibility or excessive complexity?
How can architectural block diagrams and OOP summaries be extracted from the code even when original documentation is sparse or absent?
How did you identify the bug, what was the root cause, and what steps led you to it?
What was the advantage of graph-based navigation and Obsidian over linear file reading?
How did graph-guided agent usage save tokens or reduce unnecessary code reads?
What improvements, extensions, or additional agent mechanisms would you add next?

Core Tasks
Task A — Build Grphify Graph Representation and Obsidian Documentation
• Run Grphify on the selected codebase to produce graph.json, graph.html, and GRAPHREPORT.md.
• Build a structured Obsidian vault that functions as an active knowledge space, not just a file dump.

The vault must contain at minimum:

| File | Purpose |
|---|---|
| index.md | Central entry point describing system structure and primary navigation paths |
| hot.md | Focused context page for the critical area under bug investigation |
| Additional .md pages | Document key components, investigation findings, major suspects, and the fix process |

The vault must support active navigation — every page should link to related pages. Think Wikipedia, not a folder of notes.

Task B — Reverse Engineering of Unfamiliar Code

Perform full reverse engineering of the selected codebase. Extract and present at minimum two architectural visualizations:

| Diagram | What it shows |
|---|---|
| Architectural Block Diagram | Major system components and data/control flow between them |
| OOP Diagram | Classes, modules, composition, inheritance, usage relationships, and relevant design patterns |

Do not settle for a file tree or directory listing. These diagrams must reflect genuine engineering understanding of the system.

Task C — AI Agent for Bug Detection

Build and run a CrewAI or LangGraph agent to investigate, locate, explain, and fix the bug.

Agent behavior requirements:
• The agent must operate graph-first: rely on Grphify outputs and Obsidian pages before requesting raw code files.
• Only fetch specific code snippets after the context is structured.
• You must explain: how the agent workflow is constructed, the role of each step or sub-agent, and what context-compression mechanisms you built to preserve efficiency.

Multi-agent design is preferred over a single monolithic agent. Suggested specializations:
• Agent 1: GitHub/repo navigation and code cloning
• Agent 2: Graph analysis and bug localization
• Agent 3: Code rewriting based on graph findings

Task D — Code Fix

After locating the bug, implement a real fix in the code.

Clearly present:
• What the problem was
• Why it occurred
• What change was made
• How the fix was verified

Also present a before/after knowledge state: which Obsidian pages, nodes, or links were added or updated after the fix, and how your understanding of the architecture changed.

Task E — Token Efficiency Proof

Run and compare two workflow modes:

| Mode | Description |
|---|---|
| Naive baseline | Agent reads many raw files without focused context or graph guidance |
| Graph-guided | Agent operates via Grphify outputs, index.md, hot.md, and Obsidian pages |

Report must include at minimum:

• Number of tokens consumed in each mode
• Number of files or textual units read
• Number of iterations or reasoning loops
• Speed or quality of reaching root cause and fix

Task F — Original Extensions and Initiatives

Every section of the work requires at least one original extension beyond the minimum requirements. Examples (not exhaustive):

• Rank suspect nodes by centrality or proximity to failing tests
• Auto-generate hot.md dynamically from graph.json and git diff
• Identify orphan components and auto-generate documentation for them
• Detect hidden or ambiguous dependencies and propose refactoring
• Compare architecture before/after fix using graphs or diagrams
• Generate an impact report: "what breaks if this function/class is modified?"

Planning and Efficiency Guidelines
Do
• Choose one small or medium bug, not a whole system
• Start locally: generate graph.json, index.md, and hot.md from Grphify before anything else
• Use Obsidian to build a short work map: what is the problem, who are the suspects, what was tested, what was fixed
• Activate the AI agent only after you have structured context ready
• Prefer LangGraph if working with free-tier accounts — easier to control the number of reads and steps
• Measure throughout: files read, tokens sent to LLM, tokens saved
• If using BugsInPy, work in an isolated virtual environment; Docker is recommended

Do Not
• Do not choose too many bugs or too large a project
• Do not send the entire codebase to the LLM at once
• Do not build a chatty workflow with too many agents and too many loops
• Do not start with BugsInPy if you lack experience with Python environments and dependencies
• Do not turn the assignment into a finished product — a small, well-explained, clear before/after case is better
• Do not skip documentation — without a strong README, Obsidian vault, diagrams, and screenshots, the process cannot be proven

Deliverables Checklist

Submit a complete GitHub repository containing all of the following:

• [ ] Full Python solution code
• [ ] Agent workflow implementation (CrewAI or LangGraph)
• [ ] Grphify outputs: graph.json, graph.html, GRAPHREPORT.md (or equivalent)
• [ ] Complete Obsidian vault with interlinked Markdown pages including index.md and hot.md
• [ ] Bug analysis report: problem description, root cause, investigation process, fix
• [ ] Token comparison report: baseline vs. graph-guided (with numbers)
• [ ] Architectural block diagram
• [ ] OOP diagram
• [ ] Before/after proof of code fix and knowledge state
• [ ] Documentation of the group's original ideas and extensions

README Requirements

The README.md is a core deliverable, not a formality. It must be rich, clear, and readable to an external reader.

Required README sections:

Repository description — which repo was chosen and why
Bug description — what problem was investigated
Research questions — the questions that guided the work
Architecture overview — as extracted from the code
Agent workflow description — how it was built
Grphify and Obsidian usage — how they were used and why
Reverse engineering walkthrough — the process
Bug report — root cause, fix, and verification
Before/after comparison — knowledge state and code
Token efficiency comparison — with numbers
Extensions and original ideas — what the group added
Run instructions — clear, step-by-step

The README must also include visual elements:

• Screenshots
• Graphs
• Block diagrams
• OOP diagrams
• Flow diagrams
• Any other visual that supports the analysis and demonstrates the process

Recommended Repository Structure

``
README.md
requirements.txt  (or pyproject.toml)
src/
tests/
obsidian/
    index.md
    hot.md
    [additional linked pages]
reports/
    GRAPHREPORT.md
    buganalysis.md
    tokencomparison.md
artifacts/
    graph.json
    graph.html
data/
`

Adapt the structure to your project's needs, but keep it consistent, clear, and easy to navigate.

Grading Expectations

The expected work is a complete engineering investigation demonstrating:

• Understanding of an unfamiliar codebase
• Bug detection capability in unknown code
• Extraction of architectural insights through reverse engineering
• Architectural documentation (OOP, block diagrams, Obsidian vault)
• Real improvement in the code
• Before/after proof at both the code and knowledge level
• Intelligent, token-efficient use of AI agents

This assignment is not a mechanical execution of technical steps. It is designed to test how you investigate a system, how you document it, how you operate an AI agent as an engineering tool, and how you prove that graph-guided, focused-context work is more efficient than naive full-file reading.

Key Concepts Reference

| Term | Definition |
|---|---|
| Grphify | Tool that scans files, detects relationships, and produces a structured knowledge graph (graph.json, graph.html) |
| Obsidian Vault | Interlinked Markdown knowledge space — acts as the project's Wikipedia |
| index.md | Central navigation node — the agent reads this first |
| hot.md | Focused context page for the active bug investigation area |
| Context Window | All text the model sees at a given moment — must be kept short and signal-rich |
| Lost in the Middle | LLMs perform poorly on information in the middle of long contexts — keep prompts short |
| Token Efficiency | Proven reduction in tokens consumed by using graph-guided navigation vs. naive reading |
| God Node | A node with mixed or excessive responsibility — an architectural risk |
| Hub | A legitimate central node that connects communities without being a bottleneck |
| Bridge | A node connecting two communities — valuable but a potential single point of failure |
| Community | A cluster of densely interconnected nodes — reflects architectural boundaries, not folder boundaries |
| EXTRACTED edge | Deterministic relationship found directly in code (e.g., function call, import) — high confidence |
| INFERRED edge | Relationship inferred by LLM from text/comments — partial confidence, requires verification |
| AMBIGUOUS edge | Uncertain relationship — requires human inspection |
| Compaction (/compact) | Operation that summarizes the context, moves critical rules to the edges, discards noise |
| Guided Retrieval | Read small index first → select 2–3 relevant pages → answer — not the whole repo |
| Skill (SKILL.md) | A packaged instruction set that tells an agent when and how to activate a tool |
| Skill Dropping | When the skill listing budget overflows and a skill is silently dropped from the model's view |
| Attention Budget | Self-attention is a fixed resource split across all tokens — more noise means less signal |
| Context Rot | Gradual quality decay from duplicates, distractors, and semantic noise — not a hard overflow |
| betweenness centrality | Graph metric measuring how often a node lies on paths between other nodes |
| Confusion Matrix | Used in agent evaluation to measure correct vs. incorrect decisions across test cases |

Three-Layer Architecture Summary

| Layer | Role |
|---|---|
| Files (raw input) | Code, documents, PDF, video, audio — all raw data |
| Grphify | Scans files, detects relationships, builds the graph |
| Obsidian | Displays and navigates the graph visually and textually — usable by both humans and AI agents |

Edge Type Reference

| Edge Type | Meaning | Confidence |
|---|---|---|
| EXTRACTED | Directly found in code (call, import) | High — near certain |
| INFERRED | Inferred by LLM from text and comments | Partial — requires verification |
| AMBIGUOUS | Something "smells off" — unclear relationship | Low — requires human inspection |

Five-Step Responsible Inference Protocol

Before drawing any conclusion from the graph, apply this sequence:

OBS (Observation) — State only what you see: isolated cluster, missing path, unusual hub. Do not interpret yet.
REL (Relation) — Read the edge type, direction, and label. Different edges make different claims.
CONF (Confidence) — Distinguish EXTRACTED from INFERRED. The evidence level determines how strong your conclusion can be.
CTX (Context) — Check layer, owner, date, community, tests, rationale. The same graph signal can mean something different in a different context.
SRC (Source validation) — Open source_file` before writing a conclusion. The source confirms, qualifies, or refutes what the graph suggests.

Common Interpretation Mistakes to Avoid

| Wrong assumption | Correct interpretation |
|---|---|
| "These nodes are close on screen, so they're related" | Layout is visual only — proximity has no semantic meaning |
| "This community = this package or folder" | Communities are connectivity patterns; they cross folder and technology boundaries |
| "High similarity score = duplicate, should be merged" | Similarity is an investigation prompt, not a verdict. Check purpose, consumers, and tests. |
| "This God Node is a problem" | May be a legitimate hub. Check edge types and confidence before concluding it's a bottleneck. |
| "Docs without code links = unimplemented" | May be future planned work, a backlog item, or a missing parser edge. Verify source. |
| "A pretty graph = a good conclusion" | Good conclusions require evidence type, direction, label, confidence, and source file. |