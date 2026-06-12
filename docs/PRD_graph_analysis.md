# PRD — Graph Analysis & Obsidian Knowledge Vault
## Dedicated PRD: Grphify Integration + Obsidian Vault Construction

**Version:** 1.00  
**Date:** 2026-06-12  
**Parent document:** `docs/PRD.md` — Tasks A & B  

---

## 1. Overview & Theoretical Background

### 1.1 Description

This component covers the use of **Grphify** to scan an unfamiliar Python codebase and produce a structured knowledge graph, and the subsequent construction of an **Obsidian vault** that functions as an active, agent-navigable knowledge space. The graph and vault together replace blind file reading by both human investigators and AI agents.

### 1.2 Three-Layer Architecture

| Layer | Role |
|---|---|
| Files (raw input) | Code, documents — the raw target codebase |
| Grphify | Scans files, detects relationships, builds the graph (`graph.json`, `graph.html`) |
| Obsidian | Displays and navigates the graph — usable by both humans and AI agents |

### 1.3 Theoretical Background

**Graph-Guided Navigation:**  
Rather than reading files linearly, the agent reads a structured map (the graph) first, then fetches only the relevant 2–3 nodes. This reduces the total tokens consumed and focuses the agent's attention on signal rather than noise.

**Edge Types (from PROJECT.md):**

| Edge Type | Meaning | Confidence |
|---|---|---|
| EXTRACTED | Directly found in code (call, import) | High — near certain |
| INFERRED | Inferred by LLM from text and comments | Partial — requires verification |
| AMBIGUOUS | Unclear relationship | Low — requires human inspection |

**Key Graph Concepts:**

| Term | Definition |
|---|---|
| God Node | A node with mixed or excessive responsibility — an architectural risk |
| Hub | A legitimate central node that connects communities without being a bottleneck |
| Bridge | A node connecting two communities — valuable but a potential single point of failure |
| Community | A cluster of densely interconnected nodes — reflects architectural boundaries, not folder boundaries |
| betweenness centrality | Graph metric measuring how often a node lies on paths between other nodes |

---

## 2. Grphify Requirements

### 2.1 Inputs

| Input | Description |
|---|---|
| Target codebase directory | Local path to the cloned BugsInPy project |
| Grphify configuration | Tool-specific configuration (language, output format) |

### 2.2 Outputs

| Output | Location | Description |
|---|---|---|
| `graph.json` | `artifacts/graph.json` | Machine-readable graph with nodes, edges, edge types, communities |
| `graph.html` | `artifacts/graph.html` | Interactive visual graph for human inspection |
| `GRAPHREPORT.md` | `reports/GRAPHREPORT.md` | Human-readable analysis of the graph: communities, hubs, bridges, God Nodes |

### 2.3 GRAPHREPORT.md Required Content

The report MUST address:
- Overall graph structure summary (node count, edge count, community count)
- Identification of hub nodes (high betweenness centrality)
- Identification of bridge nodes (inter-community connectors)
- Identification of God Nodes (mixed/excessive responsibility)
- List of EXTRACTED vs INFERRED vs AMBIGUOUS edges with counts
- Which nodes are most central to the bug area

---

## 3. Obsidian Vault Requirements

### 3.1 Mandatory Pages

| File | Purpose | Minimum Content |
|---|---|---|
| `obsidian/index.md` | Central entry point — agent reads this first | System structure overview; primary navigation paths; links to all major component pages |
| `obsidian/hot.md` | Focused context for the active bug investigation | Description of the bug area; suspect nodes listed; links to suspect pages; evidence type per suspect |

### 3.2 Navigation Requirements

- Every page MUST link to at least one other page (no orphan pages).
- Every page MUST be reachable from `index.md` within at most 2 hops.
- Links MUST use Obsidian `[[page_name]]` syntax.
- Think Wikipedia, not a folder of notes.

### 3.3 Page Content Standards

Each Obsidian page MUST include:
- A clear heading stating what the page covers.
- The source evidence for claims (EXTRACTED, INFERRED, or AMBIGUOUS edges from the graph).
- Links to related pages.
- For suspect pages: the specific function/class name, file path, and why it is a suspect.

### 3.4 Before/After State

- After the bug fix, the vault MUST be updated to reflect the changed understanding.
- New or updated pages are documented in `reports/buganalysis.md`.

---

## 4. Reverse Engineering Requirements (Task B)

### 4.1 Architectural Block Diagram

| Attribute | Specification |
|---|---|
| Content | Major system components; data flow arrows; control flow arrows |
| Format | Image file (`assets/block_diagram.png`) + embedded in `README.md` |
| Minimum | Must show at least the top-level modules/packages and their relationships |
| NOT acceptable | A file tree or directory listing |

### 4.2 OOP Diagram

| Attribute | Specification |
|---|---|
| Content | Classes, modules, composition, inheritance, usage relationships, design patterns |
| Format | Image file (`assets/oop_diagram.png`) + embedded in `README.md` |
| Source | Derived from the actual code — not guessed |
| NOT acceptable | A list of class names |

---

## 5. Performance Metrics

| Metric | Target |
|---|---|
| Agent 2 reads before any raw code | `index.md` + `hot.md` read first — always |
| Suspect identification | Agent identifies correct suspect node(s) using only graph context |
| Vault completeness | No orphan pages; all suspects have dedicated pages |
| GRAPHREPORT.md completeness | All four structural features reported (hubs, bridges, God Nodes, communities) |

---

## 6. Constraints

- Grphify MUST be run on the actual target codebase — not manually constructed.
- Obsidian vault pages MUST reflect findings from the graph — not invented descriptions.
- Edge type (EXTRACTED / INFERRED / AMBIGUOUS) MUST be recorded per claim in `hot.md`.
- `hot.md` MUST be focused on the bug area — not a general overview of the whole system.

---

## 7. Alternatives Considered

| Alternative | Reason not chosen |
|---|---|
| Manual code reading without graph | This IS the naive baseline used for comparison — not the primary approach |
| Single flat summary file | No navigation structure; agent cannot select relevant sections |
| RAG over raw files | No structured relationship data; cannot identify God Nodes, bridges, or communities |

---

## 8. Success Criteria

- [ ] `artifacts/graph.json` exists and is valid JSON.
- [ ] `artifacts/graph.html` opens in browser and displays the graph.
- [ ] `reports/GRAPHREPORT.md` identifies hubs, bridges, and God Nodes with reasoning.
- [ ] `obsidian/index.md` and `obsidian/hot.md` exist and are interlinked.
- [ ] At least 3 additional Obsidian pages exist, each with inbound and outbound links.
- [ ] Architectural block diagram and OOP diagram exist and reflect genuine engineering analysis.
- [ ] All research questions 1–4 are answered using graph evidence.

---

## 9. Test Scenarios

| Scenario | Expected behavior |
|---|---|
| `graph.json` is empty or malformed | `graph_service.py` raises informative error; does not crash silently |
| Obsidian page has no outbound links | Validation check flags it; page is flagged as orphan-risk |
| Agent reads `index.md` and finds no links | Reports navigation failure; does not proceed to raw code reads |
| God Node identified in graph | Recorded in `GRAPHREPORT.md` with rationale (EXTRACTED vs INFERRED) |
| `hot.md` covers wrong code area | Caught during Task E comparison — naive baseline outperforms graph-guided, which would be the anomaly signal |
