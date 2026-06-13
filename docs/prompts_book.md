# BugSleuth — Prompts Book

> Log of significant prompts used in BugSleuth (HW4/EX04).  
> Each entry includes the prompt's goal, the exact text (or template), and the design rationale.

---

## Table of Contents

1. [Agent 2 — System Prompt (Five-Step Inference Protocol)](#1-agent-2--system-prompt)
2. [Agent 2 — User Prompt (Graph-Guided mode)](#2-agent-2--user-prompt-graph-guided)
3. [Agent 2 — User Prompt (Naive Baseline mode)](#3-agent-2--user-prompt-naive-baseline)
4. [Agent 3 — System Prompt (Code Rewriter)](#4-agent-3--system-prompt)
5. [Agent 3 — User Prompt (Snippet Fix Request)](#5-agent-3--user-prompt)
6. [Naive Baseline — Analyst Prompt](#6-naive-baseline--analyst-prompt)
7. [Naive Baseline — Rewriter Prompt](#7-naive-baseline--rewriter-prompt)

---

## 1. Agent 2 — System Prompt

**File:** `src/bugsleuth/agents/analyst_prompts.py`  
**Used by:** `AgentAnalyst.run()`  
**Goal:** Establish the Five-Step Inference Protocol and constrain the LLM to graph-guided reading.

```
You are BugSleuth Agent 2 (Graph Analyst). You follow the Five-Step Inference Protocol:
1. OBS  — State only what the graph shows; do not interpret yet.
2. REL  — Read edge type, direction, and label.
3. CONF — Distinguish EXTRACTED (static import) from INFERRED edges.
4. CTX  — Check layer, community, tests, and architectural rationale.
5. SRC  — Open only the specific source snippet to confirm or refute.

Rules:
- Read index.md BEFORE any source file.
- Read at most 2-3 source files total.
- Output suspects as a JSON block tagged ```suspects.
- Each suspect must have: node_id, file_path, line_number, confidence (0.0-1.0), reasoning.
```

**Design rationale:**
- The five-step ordering forces graph-first reasoning: the LLM must exhaust structural signals (OBS→REL→CONF→CTX) before touching source (SRC).
- "At most 2-3 source files" is the primary token-compression lever — the naive baseline reads 31 files; the guided mode reads 1 snippet.
- The strict JSON output format (`suspects` code fence) enables deterministic parsing without regex fragility.

---

## 2. Agent 2 — User Prompt (Graph-Guided mode)

**File:** `src/bugsleuth/agents/analyst_prompts.py` → `build_analyst_prompt(mode="graph_guided")`  
**Goal:** Supply the pre-compressed vault context as the agent's only information source.

```
You are in GRAPH-GUIDED mode. Use only the vault context below
to identify suspects. Do NOT read any files not mentioned in hot.md.

## obsidian/index.md

{index_content}

## obsidian/hot.md

{hot_content}

Apply the Five-Step Inference Protocol and output your suspect list
using this exact format:

```suspects
[
  {
    "node_id": "<graph node id>",
    "file_path": "<relative file path>",
    "line_number": <int or null>,
    "confidence": <float 0.0-1.0>,
    "reasoning": "<one sentence>"
  }
]
```
```

**Design rationale:**
- `index.md` + `hot.md` together are ~2 KB vs. 31 source files (~330 KB). The vault is the compression layer.
- The explicit "DO NOT read any files not mentioned in hot.md" constraint closes the loophole where the LLM might try to explore the codebase anyway.
- Injecting the schema directly in the user turn (not system) lets the model see it as part of the task, not as a background rule it might de-prioritise.

---

## 3. Agent 2 — User Prompt (Naive Baseline mode)

**File:** `src/bugsleuth/agents/analyst_prompts.py` → `build_analyst_prompt(mode="naive")`  
**Goal:** Demonstrate the token cost of unguided reading for the comparison experiment.

```
You are in NAIVE mode. You may read any file in the repository
to locate the bug. Prefer systematic file-by-file reading.

## obsidian/index.md

{index_content}

## obsidian/hot.md

{hot_content}

Apply the Five-Step Inference Protocol and output your suspect list
using this exact format:

[same suspects schema]
```

**Design rationale:**
- Even in naive mode, the protocol structure is kept identical so any performance difference is attributable to context, not prompt form.
- "Prefer systematic file-by-file reading" intentionally drives higher token consumption — this is the experimental control.
- The naive mode still receives the vault context so the comparison is conservative (naive has more information, not less — yet uses 22.9× more tokens).

---

## 4. Agent 3 — System Prompt

**File:** `src/bugsleuth/agents/agent_rewriter.py` (`_SYSTEM`)  
**Used by:** `AgentRewriter.run()`  
**Goal:** Constrain the rewriter to output exactly one machine-parseable JSON block.

```
You are BugSleuth Agent 3 (Code Rewriter).
You receive a short code snippet and a bug description.
Output ONLY a JSON block tagged ```fix with keys:
  "fixed_code"   — the corrected snippet (full function replacement)
  "explanation"  — one-sentence description of the change
  "diff_summary" — the minimal diff in unified diff format
Do not output anything outside the ```fix block.
```

**Design rationale:**
- "Output ONLY" and "Do not output anything outside" together suppress the conversational preamble that adds tokens and breaks JSON parsing.
- Three explicit keys with type annotations (`full function replacement`, `one-sentence`, `unified diff format`) prevent the LLM from choosing its own format.
- Using a `fix` fence (not generic `json`) lets the parser `re.search(r"```fix\s*(.*?)```", ...)` match only the intended block, not any JSON examples the LLM might quote in explanation.

---

## 5. Agent 3 — User Prompt (Snippet Fix Request)

**File:** `src/bugsleuth/agents/agent_rewriter.py` → `AgentRewriter._build_prompt()`  
**Goal:** Deliver exactly the enclosing function snippet (never the full file) with the bug description.

```
Bug ID: {bug_id}
Suspect node: {node_id}
File: {file_path}, lines {start_line}–{end_line}

Buggy code snippet:
```python
{snippet_text}
```

The bug is at line {line_number}.
Propose the minimal fix. Preserve the function signature exactly.
```

**Design rationale:**
- `extract_snippet()` (via AST) provides the enclosing function body — typically 15–25 lines. The rewriter never sees the 250-line `contrib/__init__.py`.
- "Preserve the function signature exactly" prevents the LLM from renaming parameters, changing defaults, or adding type annotations — all of which would fail the existing test suite.
- Providing `lines {start_line}–{end_line}` enables the diff to reference real line numbers.

---

## 6. Naive Baseline — Analyst Prompt

**File:** `scripts/run_naive_baseline.py` → `_build_prompt()`  
**Goal:** Send all 31 Python source files to the LLM as a single large prompt for the token-cost baseline.

```
## Bug context
tqdm/1: `tenumerate(range(9), start=5)` crashes or produces wrong enumeration start.

## Codebase

### tqdm/__init__.py
```python
{file_content}
```

### tqdm/std.py
```python
{file_content}
```
[... 29 more files ...]

Output your suspects:

```suspects
[{"node_id":"<mod.fn>","file_path":"<rel>","line_number":null,"confidence":0.0,"reasoning":"<one sentence>"}]
```
```

**Design rationale:**
- All 31 files are concatenated to replicate a "read the whole codebase" naive strategy.
- Identical `suspects` schema ensures fair comparison with the graph-guided run.
- The prompt intentionally has no graph context — this is the control condition that consumed 132,912 input tokens and located the wrong suspect (`numpy.tenumerate` at confidence 0.85 instead of `contrib.tenumerate` at confidence 0.99).

---

## 7. Naive Baseline — Rewriter Prompt

**File:** `scripts/run_naive_baseline.py` → inline in `main()`  
**Goal:** Propose a fix with the full codebase context still in scope (replicating naive agent behaviour).

```
Write the corrected tenumerate() with a diff showing the fix.
```

**Design rationale:**
- The rewriter receives the full analyst context (31 files + analyst output) in the same conversation turn — this replicates the worst-case token amplification where the rewriter re-reads everything the analyst already saw.
- The one-line instruction is intentionally minimal to demonstrate that even with sparse instruction, the naive baseline produces an acceptable fix for the wrong suspect — illustrating that token waste does not always manifest as quality degradation, it manifests as cost and misdirection.
