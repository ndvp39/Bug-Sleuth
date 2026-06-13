# PRD — Token Efficiency Measurement
## Dedicated PRD: Naive Baseline vs. Graph-Guided Token Comparison

**Version:** 1.00  
**Date:** 2026-06-12  
**Parent document:** `docs/PRD.md` — Task E  

---

## 1. Overview & Theoretical Background

### 1.1 Description

This component implements the measurement and comparison of token consumption between two agent workflow modes:

| Mode | Description |
|---|---|
| **Naive baseline** | Agent reads many raw files without focused context or graph guidance |
| **Graph-guided** | Agent operates via Grphify outputs (`graph.json`), `index.md`, `hot.md`, and Obsidian pages |

The goal is to produce a quantitative proof that graph-guided navigation is more token-efficient than naive full-file reading, and to measure the quality difference in reaching the correct root cause and fix.

### 1.2 Theoretical Background

**Token Efficiency as a First-Class Metric:**  
Token efficiency is not a secondary concern — it is one of the three core principles of this assignment. Demonstrating measurable reduction in token consumption proves that structured, graph-guided context is superior to bulk file ingestion.

**Attention Budget:**  
Self-attention is a fixed resource split across all tokens in the context window. Each irrelevant token displaces a relevant one. By reading only `index.md` + 2–3 focused pages instead of raw source files, the attention budget is spent on signal rather than noise.

**"Lost in the Middle" Measurement:**  
The naive baseline is explicitly designed to exhibit the "Lost in the Middle" failure mode — where critical bug information is buried in a long context. The comparison report quantifies this degradation.

**Context Window:**  
All text the model sees at a given moment — must be kept short and signal-rich. Token tracking measures the total context window usage per mode, not just output tokens.

---

## 2. Specific Requirements

### 2.1 Token Tracker Module (`token_tracker.py`)

| Attribute | Specification |
|---|---|
| Location | `src/bugsleuth/services/token_tracker.py` |
| Responsibility | Count tokens per LLM call; accumulate per run mode; generate report |
| Thread safety | Token counters protected with locks (shared resource) |
| API calls | Reads token counts from LLM API response metadata; does NOT call LLM itself |

**Required tracking fields per run:**

| Field | Description |
|---|---|
| `mode` | `"naive"` or `"graph_guided"` |
| `total_input_tokens` | Sum of input tokens across all LLM calls |
| `total_output_tokens` | Sum of output tokens across all LLM calls |
| `files_read` | Number of distinct files or textual units sent to LLM |
| `iterations` | Number of reasoning loops / agent steps |
| `time_to_root_cause_seconds` | Elapsed time from run start to bug location |
| `root_cause_correct` | Boolean — did the agent reach the correct location? |

### 2.2 Naive Baseline Mode

**Definition:**  
The naive baseline agent reads raw source files without first consulting the graph or Obsidian vault. It does NOT use `graph.json`, `index.md`, or `hot.md`.

**Implementation requirement:**  
The same agent pipeline MUST support both modes via a configuration flag (`mode` in `config/setup.json`). This ensures the comparison is of the navigation strategy, not of different codebases.

**Naive behavior:**
- Agent receives a list of all files in the target codebase directory.
- Agent reads files sequentially or based on file name heuristics.
- No graph-based prioritization of which files to read.

### 2.3 Graph-Guided Mode

**Definition:**  
The graph-guided agent reads `index.md` first, selects 2–3 suspect pages from the Obsidian vault, reads `hot.md`, and only then fetches specific code snippets for the top-ranked suspects.

**Implementation requirement:**  
This is the primary operating mode. Token counts from this mode MUST be lower than the naive baseline.

### 2.4 Comparison Report (`tokencomparison.md`)

The report MUST include at minimum:

| Section | Required content |
|---|---|
| Summary table | Side-by-side comparison of all tracked fields for both modes |
| Token savings | Absolute and percentage reduction in input tokens |
| File reads savings | Absolute and percentage reduction in files/units read |
| Iteration savings | Absolute and percentage reduction in reasoning loops |
| Quality comparison | Did both modes reach the correct root cause? How quickly? |
| Analysis | Why graph-guided mode was more efficient (explanation with evidence) |

**Required summary table format:**

| Metric | Naive Baseline | Graph-Guided | Savings |
|---|---|---|---|
| Input tokens | X | Y | X-Y (Z%) |
| Output tokens | X | Y | X-Y (Z%) |
| Files/units read | X | Y | X-Y (Z%) |
| Iterations | X | Y | X-Y (Z%) |
| Time to root cause | X sec | Y sec | X-Y sec |
| Root cause correct | Yes/No | Yes/No | — |

---

## 3. Expected Input / Output

### 3.1 Inputs

| Input | Description |
|---|---|
| `config/setup.json` | Contains `mode` flag: `"naive"` or `"graph_guided"` |
| LLM API responses | Token count metadata from each API call |
| Agent execution log | Sequence of steps, files read, iterations |

### 3.2 Outputs

| Output | Location | Description |
|---|---|---|
| Token comparison report | `reports/tokencomparison.md` | Quantitative comparison with numbers |
| Raw token logs | `data/token_logs/` | Per-call logs for reproducibility |

---

## 4. Performance Metrics

| Metric | Target |
|---|---|
| Token reduction | Graph-guided MUST consume measurably fewer tokens than naive |
| File read reduction | Graph-guided MUST read fewer files/units than naive |
| Accuracy | Graph-guided MUST reach the correct root cause (at least as accurately as naive) |
| Report completeness | All required fields present in `tokencomparison.md` |

---

## 5. Constraints

- Both modes MUST investigate the same bug in the same codebase.
- The only variable between modes is the navigation strategy — not the LLM, not the prompt templates.
- Raw token logs MUST be saved for reproducibility.
- Token counting MUST use actual API response metadata — not estimates.

---

## 6. Alternatives Considered

| Alternative | Reason not chosen |
|---|---|
| Estimated token counts (manual counting) | Inaccurate; not provably reproducible |
| Different LLMs per mode | Confounds the comparison — framework, not model, must differ |
| Measuring only output tokens | Input token volume is the main driver of "Lost in the Middle" — both must be measured |

---

## 7. Success Criteria

- [ ] `token_tracker.py` correctly records tokens for both modes.
- [ ] Naive baseline run completes and produces a token log.
- [ ] Graph-guided run completes and produces a token log.
- [ ] `reports/tokencomparison.md` exists with a complete summary table and numbers.
- [ ] Graph-guided mode shows measurably lower token consumption than naive baseline.
- [ ] Research questions 6 and 7 are answered with the numbers from this report.

---

## 8. Test Scenarios

| Scenario | Expected behavior |
|---|---|
| LLM API does not return token count metadata | `token_tracker.py` raises informative warning; run continues; report notes missing data |
| Naive and graph-guided reach same token count | Report flags this as anomalous; investigation of vault quality triggered |
| Graph-guided uses MORE tokens than naive | Report flags this as anomalous; indicates `hot.md` or `index.md` quality issue |
| Token log file already exists | New run appends with timestamp prefix — does not overwrite |
| `mode` flag missing from config | Config validation raises error with clear message at startup |
