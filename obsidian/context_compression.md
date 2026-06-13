# Context Compression — Keeping the Context Window Short
## BugSleuth Compaction Strategy

**← [[agent_workflow]] | ← [[index]] | → [[research_questions]]**

---

## Why Context Compression Matters

Self-attention is a fixed resource split across every token in the context window. Each irrelevant token displaces a relevant one. As the context grows:

1. **"Lost in the Middle"** — critical information buried mid-context degrades LLM reasoning. Studies show models perform best when key facts appear at the start or end of the context.
2. **Context rot** — gradual quality decay from duplicate paths, distractors, and stale intermediate results accumulating across agent turns.
3. **Token cost** — larger contexts mean more input tokens, higher API cost, and slower response time.

BugSleuth applies four distinct compression mechanisms to keep every LLM call under ~2,000 tokens of input.

---

## Mechanism 1 — Graph-Guided Scoping (pre-LLM)

**Where**: `AgentNavigator._scope_by_graph()`  
**Compression ratio**: ~94% (14 nodes out of 326)

Before any LLM call is made, the Navigator scopes the file inventory to only the files belonging to hot communities (10 and 17 in the tqdm case). This is pure algorithmic filtering — zero tokens spent.

```
All files in repo:  15 Python files  (~3,800 lines total)
After graph scope:   2 Python files  (contrib/__init__.py + tests_contrib.py)
                                      (~142 lines total)
Compression:        ~96% of source lines eliminated before LLM sees anything
```

**Implementation**: `_HOT_COMMUNITIES = [10, 17]` in `AgentNavigator`. Community membership is read directly from `graph.json` node metadata — no LLM required.

---

## Mechanism 2 — Vault-First Retrieval (structured context)

**Where**: `AgentAnalyst._read_vault_page()`  
**Compression ratio**: ~85–90% vs naive file reading

The Analyst reads two vault pages instead of source files:

| What naive reads | What graph-guided reads | Token difference |
|---|---|---|
| 15 raw `.py` files | `index.md` (~116 lines) | |
| ~3,800 source lines | `hot.md` (~180 lines) | |
| ~15,000–20,000 tokens | ~1,200 tokens | **~92% reduction** |

Vault pages are pre-digested summaries: they contain the architectural meaning, the bug location, the suspect node ID, and the exact line number — information that would take hundreds of source lines to infer from scratch.

**Placement rule**: the vault content is placed at the **start** of the user-turn prompt, before the output schema instruction. Critical context at the start of the prompt — not the middle — is the direct application of the "Lost in the Middle" mitigation.

```python
# analyst_prompts.py — critical context at prompt START
return (
    f"{mode_instruction}\n\n"          # ← mode context (start)
    f"## obsidian/index.md\n\n{index_content}\n\n"   # ← signal
    f"## obsidian/hot.md\n\n{hot_content}\n\n"       # ← signal
    f"Apply the Five-Step Inference Protocol...\n\n"  # ← instruction (end)
    f"{suspects_schema}"               # ← output schema (end)
)
```

---

## Mechanism 3 — Snippet Extraction (function-level reads)

**Where**: `snippet_extractor.extract_snippet()`  
**Compression ratio**: ~78–95% vs reading full file

The Rewriter never reads a full source file. The `extract_snippet()` function uses AST traversal to return only the enclosing function:

```
Full file:  contrib/__init__.py  =  81 lines
Function:   def tenumerate(...)  =  18 lines  (22% of file)
Savings:    63 lines / ~78% reduction per file read
```

For larger files the savings are greater:
- `std.py` (~800 lines) → `std.tqdm.__init__` (~60 lines) = 93% reduction
- `utils.py` (~300 lines) → `ObjectWrapper.__init__` (~15 lines) = 95% reduction

**Hard guard**: `FullFileRejectedError` is raised if the suspect has no `line_number`. This makes it structurally impossible for the Rewriter to accidentally ingest a full file.

---

## Mechanism 4 — State Compaction at Agent Handoffs

**Where**: `workflow.py` — each node calls `.to_dict()` before writing to `WorkflowState`  
**Compression ratio**: eliminates unbounded accumulation

In a naive multi-agent system, each agent appends its full output to a growing conversation history. After three agents, the context contains everything all three agents saw. BugSleuth resets the context at each handoff:

```
After Navigator:  WorkflowState["navigator_output"] = {
    "total_files": 15,
    "scoped_files": 2,
    "scoped_paths": ["contrib/__init__.py", "tests/tests_contrib.py"],
    "graph_community_ids": [10, 17]
}
# FileEntry objects, Pathlib paths, stat data → DISCARDED
```

```
After Analyst:  WorkflowState["analyst_output"] = {
    "mode": "graph_guided",
    "input_tokens": 1200,
    "output_tokens": 180,
    "suspects": [{"node_id": "contrib.tenumerate", "confidence": 0.95, ...}]
}
# Raw LLM response text, vault content → DISCARDED
```

The Rewriter receives only the suspects list — not the Analyst's full prompt, not the vault text, not the Navigator's file inventory. Each agent starts with a clean, minimal context.

---

## Summary: Token Budget per Pipeline Run

| Stage | Mechanism | Tokens consumed |
|---|---|---|
| Navigator | Graph scoping (no LLM) | 0 |
| Analyst (graph-guided) | Vault-first: index.md + hot.md | ~1,200 input + ~180 output |
| Rewriter | Snippet only: 18-line function | ~400 input + ~120 output |
| **Total (graph-guided)** | | **~1,600 input / ~300 output** |
| **Total (naive baseline)** | Full files, no vault | **~16,000 input / ~400 output** |
| **Savings** | | **~90% input token reduction** |

---

## What Would Break Compression

| Anti-pattern | Why it breaks compression | Guard in place |
|---|---|---|
| Analyst reads raw source files | Eliminates vault-first benefit | System prompt instructs against it; vault is the only input |
| Rewriter reads full file | Defeats snippet extraction | `FullFileRejectedError` on missing `line_number` |
| State carries raw outputs | Context accumulates across agents | `.to_dict()` enforced in each workflow node |
| Critical context in middle of prompt | "Lost in the Middle" degradation | Vault content placed at start of user prompt |
| Naive mode used as primary | Baseline exists for comparison only | `mode` config flag; graph-guided is the default |

---

## Links

- [[agent_workflow]] — workflow architecture and agent roles
- [[index]] — vault navigation map
- [[research_questions]] — RQ6 and RQ7 quantify the token savings
- [[hot]] — the vault page the Analyst reads (the compressed signal source)
