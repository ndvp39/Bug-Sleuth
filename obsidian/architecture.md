# tqdm Architecture — Reverse Engineered from Graph
## Four-Layer Architecture · 326 nodes · 26 communities

**← [[index]] | → [[god_nodes]] | → [[contrib_module]]**

---

## Overview

tqdm's architecture is a **layered plugin system** with a stable core and independently deployable rendering backends. The architecture was extracted entirely from the dependency graph — no documentation was required.

```
┌──────────────────────────────────────────────────────────────────────┐
│  Layer 4: TEST                                                       │
│  tests_tqdm(72) tests_perf(18) tests_contrib(6) tests_pandas(9) ... │
│  12 test communities, each paired with its target layer              │
├──────────────────────────────────────────────────────────────────────┤
│  Layer 3: EXTENSION                                                  │
│  contrib(8) contrib.concurrent(5) keras(7) contrib.itertools(2)     │
│  Thin wrappers over Layer 1. Bridge-only coupling to core.           │
├──────────────────────────────────────────────────────────────────────┤
│  Layer 2: RENDERING                                                  │
│  notebook(9) gui(6) auto/autonotebook alias web(37)                 │
│  Backend-specific subclasses of std.tqdm                             │
├──────────────────────────────────────────────────────────────────────┤
│  Layer 1: CORE                                                       │
│  std(40+) utils(35) _monitor(20) __init__/bootstrap(20)             │
│  God Nodes: std, utils, std.tqdm                                     │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Layer 1 — Core (Communities 1, 3, 6, 7, 11, 15)

### `std.py` — The God Module (Community 1, 40 nodes)

The architectural center of mass. Contains:
- `tqdm` — the base class (40 methods, God Node, betweenness 0.0052)
- `TqdmWarning` — warning class
- `TqdmDefaultWriteLock` — thread/multiprocess lock (Community 11, 8 nodes)
- `trange` — convenience wrapper
- `TqdmKeyError`, `TqdmTypeError` — exception types

**Design pattern**: God Object. `std.tqdm` handles formatting, iteration, threading, display, lifecycle, and extension hooks in a single class. This is a deliberate design choice for a utility library — it reduces API surface for callers.

**Coupling**: `std` has the highest betweenness centrality in the graph (0.0116). Every inter-layer path crosses through `std` or `std.tqdm`. Any change to `tqdm.__init__` signature is a breaking change for all callers in Layers 2 and 3.

### `utils.py` — Shared Utilities (Communities 6, 7, 15, 35 nodes total)

Three utility class families:
- `_OrderedDict` (Community 6, 12 nodes) — custom ordered dict for Python 2/3 compat
- `ObjectWrapper` + `CallbackIOWrapper` + `SimpleTextIOWrapper` (Community 7, 11 nodes) — IO wrapper hierarchy
- `Comparable` (Community 15, 7 nodes) — mixin for comparison operators

All three communities connect to the rest of the graph only through the `utils` module node (bridge), making `utils` the second-highest betweenness node (0.0058).

### `_monitor.py` — Background Thread (Community 3, 20 nodes shared)

`TMonitor` runs as a daemon thread to auto-refresh progress bars at fixed intervals. Key methods: `__init__`, `exit`, `get_instances`, `report`. Community 3 also contains the bootstrap modules (`__init__`, `__main__`, `_main`) — these share the community because they all import from `_monitor` at package load time.

---

## Layer 2 — Rendering (Communities 2, 8, 16)

### `notebook.py` — Jupyter Backend (Community 8, 9 nodes)

`tqdm_notebook` subclasses `std.tqdm` and overrides `display()`, `__iter__()`, and `close()` to render HTML widgets instead of terminal escape codes. The 9-node community is self-contained: all Jupyter-specific logic is isolated here.

### `gui.py` — Matplotlib Backend (Community 16, 6 nodes)

`tqdm_gui` subclasses `std.tqdm` and renders into a Matplotlib figure. Minimal community (6 nodes) — only the class and its 5 methods.

### Alias Web (Community 2, 37 nodes)

The largest non-test community. Contains `auto.py`, `autonotebook.py`, and the legacy `_tqdm.py`, `_tqdm_gui.py`, `_tqdm_notebook.py`, `_utils.py` re-export modules. This community exists to preserve backward compatibility: old code that imported `from tqdm._tqdm import tqdm` still works. The 37-node size reflects the cost of maintaining compatibility shims.

---

## Layer 3 — Extensions (Communities 10, 14, 18, 23)

**Key architectural property**: all extension modules connect to the core via a single bridge node each. This isolation means extension bugs cannot propagate to the core — but it also means core interface changes can silently break extensions.

| Community | Module | Size | Purpose |
|---|---|---|---|
| 10 | `contrib/__init__.py` | 8 | `tenumerate`, `tzip`, `tmap` wrappers — **bug lives here** |
| 18 | `contrib/concurrent.py` | 5 | `process_map`, `thread_map` parallel wrappers |
| 14 | `contrib/keras.py` | 7 | `TqdmCallback` for Keras training loops |
| 23 | `contrib/itertools.py` | 2 | `product` wrapper |

See [[contrib_module]] for Community 10 deep dive.

---

## Layer 4 — Tests (12 communities)

| Community | Test module | Paired layer |
|---|---|---|
| 0 | `tests_tqdm` (72 nodes) | Layer 1 core bar |
| 4 | `tests_perf` (18 nodes) | Layer 1 performance |
| 5 | `tests_synchronisation` (13 nodes) | Layer 1 threading |
| 9 | `tests_pandas` (9 nodes) | Layer 3 extension |
| 17 | `tests_contrib` (6 nodes) | Layer 3 — **failing test** |
| 12 | `tests_main` (8 nodes) | Layer 1 CLI |
| 19 | `tests_itertools` (5 nodes) | Layer 3 extension |
| 20 | `tests_concurrent` (4 nodes) | Layer 3 extension |
| 24 | `tests_keras` (2 nodes) | Layer 3 extension |
| 25 | `tests_version` (2 nodes) | Package version |

---

## Data Flow — Normal Progress Bar Usage

```
User code
    │
    ▼
tqdm(iterable, **kwargs)           ← std.tqdm.__init__
    │
    ├── TqdmDefaultWriteLock        ← threading safety
    │
    ├── _monitor.TMonitor           ← optional auto-refresh thread
    │
    └── for item in iterable:
            std.tqdm.update()       ← per-iteration display update
                │
                └── std.tqdm.display() → writes to sys.stderr
```

## Data Flow — `tenumerate` Buggy Path

```
User code: tenumerate(iterable, start=5)
    │
    ▼
contrib.tenumerate(iterable, start=5, tqdm_class=tqdm_auto)
    │
    ▼  [BUG: start passed to tqdm_class, not enumerate]
tqdm_auto(iterable, 5)             ← 5 interpreted as "total" by tqdm
    │
    ▼
enumerate(tqdm_obj)                ← no start arg → starts at 0
    │
    ▼
[(0, item0), (1, item1), ...]      ← WRONG: should start at 5
```

---

## Non-Obvious Architectural Findings

1. **`__init__.py` is not the central hub** — `std.py` is. The package entry point (`__init__`) has betweenness 0.0 and lives in the bootstrap community. This is surprising for a library where `from tqdm import tqdm` is the canonical import.

2. **The alias web (Community 2) is larger than the Jupyter backend** — 37 nodes vs. 9 nodes. Backward compatibility costs more code than a full rendering backend.

3. **All 500 edges are EXTRACTED** — tqdm uses zero dynamic dispatch or string-based imports. This makes the graph fully reliable as an architectural map.

4. **Extensions are structurally isolated by design** — each extension community connects to core via a single bridge. This is intentional modular design, but creates a risk: extension-to-core interface mismatches go undetected until a test runs.

---

## Links

- [[index]] — vault navigation map
- [[hot]] — bug investigation hot zone
- [[god_nodes]] — detailed God Node analysis
- [[contrib_module]] — `contrib/__init__.py` full investigation
- [[bug_report]] — root cause and fix
