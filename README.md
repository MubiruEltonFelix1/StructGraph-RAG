# StructGraph-RAG

**A zero-framework, structure-aware Graph-RAG research and engineering project in Python.**

> **Status: In development — architecture scaffolded, retrieval pipeline not implemented.**
>
> This repository currently contains typed module boundaries and implementation TODOs. It does not yet parse production documents, compute embeddings, retrieve context, call an LLM, or render the inspector UI. The README describes the intended design, not completed or benchmarked capabilities.

StructGraph-RAG explores whether preserving document structure and explicit cross-references can improve retrieval over ordinary flat chunking. Its goal is to represent a document as a navigable graph, use vector similarity to find relevant entry points, and use bounded graph traversal to restore parent context and related definitions or exceptions.

## Contents

- [Project goals](#project-goals)
- [Problem and motivation](#problem-and-motivation)
- [Conceptual architecture](#conceptual-architecture)
- [Graph data model](#graph-data-model)
- [Retrieval pipeline](#retrieval-pipeline)
- [Algorithms and design choices](#algorithms-and-design-choices)
- [Repository structure](#repository-structure)
- [Technology and dependencies](#technology-and-dependencies)
- [Setup and current status](#setup-and-current-status)
- [Planned usage](#planned-usage)
- [Evaluation plan](#evaluation-plan)
- [Break Lab and failure cases](#break-lab-and-failure-cases)
- [Integration boundary](#integration-boundary)
- [Limitations and trade-offs](#limitations-and-trade-offs)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)

## Project goals

StructGraph-RAG is intended to:

1. Preserve headings, sections, paragraphs, tables, definitions, and reading order during ingestion.
2. Represent structural and semantic links in a small adjacency-list graph rather than requiring a graph database.
3. Combine vector-based candidate discovery with deterministic graph expansion.
4. Keep retrieved context bounded by a configurable token budget.
5. Reduce redundant context with normalized similarity and a diversity-selection step.
6. Compare Graph-RAG with a transparent flat-retrieval baseline and report where either approach works better.
7. Make retrieval decisions inspectable through a future visual trace.
8. Keep parsers, embedding backends, LLM providers, and downstream integrations replaceable.

This is an experimental retrieval engine, not a claim that graph retrieval is always superior. The benchmark suite is intended to make its strengths and weaknesses measurable.

## Problem and motivation

Fixed-size chunking is straightforward and is a useful baseline. However, a chunk boundary can separate a rule from its parent heading, a definition from its usage, or a main policy from an exception several sections away. A vector search may find the most similar sentence without recovering the context needed to interpret it correctly.

StructGraph-RAG treats a document as more than an ordered list of text fragments:

- **Vector search** finds one or more likely entry nodes.
- **Structural traversal** recovers useful parent context, such as a section heading.
- **Cross-reference traversal** follows explicit links to definitions, exceptions, and related provisions.
- **Budgeting and deduplication** limit the amount of context sent downstream.
- **Reading-order reconstruction** makes the selected context coherent for a reader or language model.

The central hypothesis is that this hybrid approach can improve contextual recall and multi-hop question answering on documents whose meaning depends on structure and references. Evaluation is required to verify that hypothesis for each dataset.

## Conceptual architecture

```mermaid
flowchart LR
    A[Markdown / PDF / API spec / handbook] --> B[Parser]
    B --> C[DocumentGraph]
    X[Cross-reference extractor] --> C
    C --> D[Node text and metadata]
    D --> E[Embedding adapter]
    Q[Question] --> F[Query embedding]
    F --> G[Vector entry-point search]
    E --> G
    G --> H[Parent context via CONTAINS]
    H --> I[Budgeted REFERENCES traversal]
    I --> J[Deduplication and reranking]
    J --> K[Reading-order reconstruction]
    K --> L[Grounded prompt / answer adapter]
    K --> M[Retrieval inspector and evaluation]
```

The drawing shows the intended flow. Several stages are currently placeholders and must be implemented before the pipeline can run end to end.

### Planned three-panel inspector

The future UI is planned to show:

1. **Query and results:** the question, selected strategy, and final context nodes.
2. **Graph trace:** vector entry points, parent climbs, reference jumps, visited nodes, and budget decisions.
3. **Source view:** original text, node IDs, citations, and reading order.

The implementation choice between Streamlit and a FastAPI plus browser-canvas UI is still open. Pyvis is a possible visualization dependency, not a current requirement.

## Graph data model

### Nodes

A node represents one meaningful document element: a document, section, heading, paragraph, list item, table, definition, or similar unit. The initial `Node` model contains:

- `id`: stable unique identifier within the graph;
- `kind`: node category, such as `heading`, `paragraph`, or `table`;
- `text`: extracted text used for display and retrieval;
- `title`: optional short label;
- `metadata`: source location and parser-specific attributes;
- `embedding`: optional vector associated with the node.

The current Python model is a starting point. Stable ID generation, source offsets, token counting, serialization, and validation rules remain to be designed.

### Edges

The intended adjacency representation is `adj[source_id] -> outgoing edges`. Edges are directed and carry a type and optional weight:

| Edge | Intended direction | Purpose |
|---|---|---|
| `CONTAINS` | parent section → child element | Preserve hierarchy; retrieval may traverse this edge in reverse to climb from a match to its parent. |
| `NEXT` | earlier element → next element | Preserve document reading order. |
| `REFERENCES` | mentioning element → referenced element | Link explicit cross-references, such as a rule to its definition or exception. |

Direction is explicit to avoid ambiguity. In particular, parent recovery from a leaf requires following incoming `CONTAINS` links (or maintaining a reverse index); it is not the same as following the parent-to-child edge direction.

The starter `DocumentGraph` holds a `nodes` dictionary and an adjacency dictionary of outgoing `Edge` objects. Endpoint validation, reverse adjacency, duplicate-edge policy, cycle handling, and serialization are planned implementation tasks.

## Retrieval pipeline

The intended graph retrieval flow is:

1. **Prepare the graph.** Parse document structure, assign node IDs, attach source metadata, create `CONTAINS` and `NEXT` edges, resolve explicit references, and compute embeddings using a selected adapter.
2. **Find entry nodes.** Embed the query and compare it with eligible node vectors using unit-normalized cosine similarity. Keep the highest-scoring leaf or content nodes as entry points.
3. **Recover structural context.** Follow the structural hierarchy from the entry points to include useful parent headings. The implementation must account for the directed edge convention described above.
4. **Expand references.** Traverse a configurable number of `REFERENCES` hops, initially one hop, while tracking visited nodes and enforcing an approximate token budget.
5. **Filter and diversify.** Remove duplicate or highly redundant candidates and balance relevance with diversity using a Maximal Marginal Relevance (MMR)-style score or an equivalent projection-based method.
6. **Restore reading order.** Arrange the selected nodes using `NEXT` relationships, with deterministic behavior when links are missing or cyclic.
7. **Build grounded context.** Format text with stable node IDs and source information so a generator can cite the retrieved evidence.
8. **Record the trace.** Return the selected nodes and retrieval metadata (scores, traversal reasons, depth, and budget usage) for debugging and evaluation.

The concrete scoring formula, token counting strategy, tie-breaking rules, and behavior on malformed graphs must be documented and tested as the implementation develops.

## Algorithms and design choices

### Adjacency-list graph

For $V$ nodes and $E$ edges, an adjacency list stores the graph in $O(V + E)$ space. A breadth-first traversal over the reachable subgraph is $O(V_r + E_r)$, where $V_r$ and $E_r$ are the visited nodes and edges. This is a practical representation for local document graphs and does not require an external graph service.

### Unit-normalized cosine similarity

The intended similarity between vectors $a$ and $b$ is:

$$
\operatorname{cos}(a,b) = \frac{a \cdot b}{\|a\|_2\,\|b\|_2}
$$

Normalizing vectors prevents vector magnitude alone from determining relevance. Zero vectors, mismatched dimensions, and non-finite values need explicit handling; that behavior is not implemented yet.

### Diversity selection

A future MMR selection step can choose a set that is relevant to the query while reducing redundancy among selected nodes. A common form is:

$$
\operatorname{MMR}(d) = \lambda\,\operatorname{Rel}(d,q) - (1-\lambda)\max_{s \in S}\operatorname{Sim}(d,s)
$$

Here $q$ is the query, $S$ is the set already selected, and $\lambda \in [0,1]$ controls relevance versus diversity. The repository includes a placeholder for this behavior; no MMR implementation or benchmark result is claimed.

### Token-budgeted expansion

The graph traversal is intended to stop before the selected context exceeds a configurable budget. Initial token estimates may use a documented heuristic, but a production integration should use the tokenizer corresponding to its model. A node that does not fit should not silently cause the entire retrieval to fail; exact inclusion and prioritization rules remain to be specified.

## Repository structure

The current workspace has been scaffolded as follows:

```text
StructGraph-RAG/
├── .gitignore
├── README.md
├── app.py
├── requirements.txt
├── core/
│   ├── __init__.py
│   ├── graph.py
│   └── vectors.py
├── ingestion/
│   ├── __init__.py
│   ├── parser.py
│   ├── xref_extractor.py
│   └── embedder.py
├── retrieval/
│   ├── __init__.py
│   ├── flat_retriever.py
│   ├── graph_retriever.py
│   └── generator.py
├── eval/
│   ├── __init__.py
│   ├── benchmark.py
│   ├── test_queries.json
│   └── break_lab.py
└── integrations/
    ├── __init__.py
    └── brainbolt_api.py
```

### Module responsibilities

- **`core/graph.py`** — `Node`, `Edge`, `DocumentGraph`, graph storage, bounded traversal, and reading-order reconstruction.
- **`core/vectors.py`** — normalization, cosine similarity, projection, and diversity selection.
- **`ingestion/parser.py`** — convert supported source formats into graph nodes and structural edges.
- **`ingestion/xref_extractor.py`** — identify and resolve explicit references such as section numbers and appendix labels.
- **`ingestion/embedder.py`** — interchangeable embedding contract and a future offline baseline.
- **`retrieval/flat_retriever.py`** — fixed-size chunking control strategy for comparison.
- **`retrieval/graph_retriever.py`** — vector search plus structural and reference expansion.
- **`retrieval/generator.py`** — grounded prompt formatting and a provider-neutral generation boundary.
- **`eval/benchmark.py`** — run strategies against reviewed test data and report metrics.
- **`eval/test_queries.json`** — starter categories for single-hop, exception, and multi-hop questions; expected evidence IDs still need to be populated.
- **`eval/break_lab.py`** — planned adversarial scenarios for cycles, high-degree graphs, orphaned exceptions, and vector magnitude bias.
- **`integrations/brainbolt_api.py`** — downstream boundary for graph construction and quiz-context selection.
- **`app.py`** — future retrieval inspector entry point.

## Technology and dependencies

- **Language:** Python 3.10 or later (the scaffold uses modern type syntax).
- **Core approach:** standard-library-first Python, explicit data structures, and directly testable algorithms.
- **Potential optional adapters:** PDF extraction, sentence-transformers or hosted embedding APIs, Streamlit or FastAPI, Pyvis, and an LLM provider SDK.
- **Framework policy:** LangChain, LlamaIndex, and Chroma are intentionally not part of the planned core. Optional integrations can be added behind narrow interfaces if a later implementation requires them.

At present, `requirements.txt` contains no installable runtime dependencies. Optional packages should be added only when their corresponding features are implemented, with versions and setup instructions documented.

## Setup and current status

### Requirements

- Python 3.10+
- Git (optional, for version control)

### Get the project

Clone or download this repository, then open a terminal at its root. No package installation is required to inspect the scaffold.

### Current implementation state

The core module boundaries and type-hinted starter models are in place, but most behavior intentionally raises `NotImplementedError`. For example, the graph traversal, vector operations, parser, retrievers, benchmark, and app are not runnable features yet. This is deliberate: the scaffold is designed to make the implementation order and responsibilities clear without presenting unfinished behavior as production-ready.

There is not yet a complete end-to-end quickstart command. Once a minimal parser, deterministic offline embedder, and retriever are implemented, add a runnable example here and keep it covered by automated tests.

## Planned usage

The intended public workflow will look conceptually like this once implemented:

```python
from integrations.brainbolt_api import build_graph, select_quiz_contexts

with open("handbook.md", encoding="utf-8") as source:
    graph = build_graph(source.read())

context_node_ids = select_quiz_contexts(
    graph,
    num_questions=10,
    difficulty="mixed",
)
```

This example is illustrative only: `build_graph()` and `select_quiz_contexts()` currently contain TODO placeholders and will raise `NotImplementedError`.

Planned difficulty mapping for BrainBolt integration:

| Difficulty | Intended context shape |
|---|---|
| Easy | A directly relevant leaf node. |
| Medium | A parent-and-child combination that tests contextual understanding. |
| Hard | A multi-hop path involving a cross-reference, exception, or definition. |
| Mixed | A balanced selection across the supported levels. |

The integration should return evidence/context identifiers rather than taking ownership of quiz UI, question authoring, or the downstream application's data model.

## Evaluation plan

The project aims to compare three strategies on the same documents and questions:

1. **Flat baseline:** fixed-size text chunks, top-$k$ similarity.
2. **Parent-child retrieval:** vector results plus structural parent context.
3. **Graph-RAG:** parent context plus bounded reference expansion, deduplication, and reading-order reconstruction.

Planned metrics include:

| Metric | What it is intended to measure |
|---|---|
| Context Recall@K | Whether required evidence appears in the retrieved context. |
| Multi-hop accuracy | Whether the evidence set supports questions requiring linked facts. |
| Token efficiency | Useful evidence relative to the context budget used. |
| Latency | Retrieval time, reported separately from embedding/model latency. |
| Citation coverage | Whether generated claims can be tied to selected source nodes. |

The benchmark should report dataset composition, parameters, tokenization method, and per-query errors. No performance numbers are included until the benchmark has been implemented and run on a reviewed dataset. Retrieval quality depends on parser accuracy, reference resolution, embedding choice, and the document domain.

## Break Lab and failure cases

The Break Lab is intended to test where the system breaks rather than only showcase successful examples:

- **Circular references:** traversal must terminate using a visited set and bounded depth.
- **Hairball graphs:** high-degree nodes must not exhaust the token budget or dominate all results.
- **Orphaned exceptions:** a relevant exception should be discoverable and its missing links should be diagnosable.
- **Dot-product magnitude bias:** vector magnitude must not overpower direction when cosine similarity is intended.
- **Missing or broken references:** unresolved labels should be reported without corrupting the graph.
- **Cycles in reading order:** reconstruction must be deterministic and should flag invalid ordering relationships.
- **Budget pressure:** the system should make clear which nodes were omitted and why.

These are planned checks, not currently passing tests. The placeholder functions in `eval/break_lab.py` must be implemented before they can be used as automated validation.

## Integration boundary

`integrations/brainbolt_api.py` is planned to expose two small functions:

- `build_graph(document_text)` — parse and prepare a graph using configured adapters;
- `select_quiz_contexts(graph, num_questions=10, difficulty="mixed")` — select diverse evidence contexts suited to quiz difficulty.

The integration is intentionally separate from graph algorithms and UI concerns. It should make no assumptions about BrainBolt storage, user authentication, or question-generation APIs. Those concerns belong to the downstream application.

## Limitations and trade-offs

- **Graph quality depends on parsing.** Bad heading hierarchy or reference resolution can create misleading paths.
- **References are not always explicit.** A regex extractor can miss paraphrased links and can produce false matches.
- **Graph traversal can add noise.** A connected node is not necessarily relevant; depth, edge type, score, and budget need tuning.
- **Embeddings are a dependency choice.** A lightweight offline baseline is convenient but may be less semantically capable than a model-backed encoder.
- **Token counting is model-dependent.** Character or word estimates are not equivalent to a model tokenizer.
- **Graph-RAG adds implementation complexity.** For short, self-contained documents, flat retrieval may be simpler and just as effective.
- **No universal win is assumed.** The benchmark must identify the document/question types where graph context helps and where it hurts.
- **The current repository is a scaffold.** APIs and data models may change as these assumptions are tested.

## Roadmap

1. **Core correctness:** graph validation, reverse hierarchy lookup, BFS bounds, deterministic order reconstruction, and vector edge cases.
2. **Offline vertical slice:** Markdown parsing, deterministic local embedding baseline, and a working flat retriever.
3. **Graph retrieval:** parent context, reference expansion, budgeting, deduplication, and trace metadata.
4. **Golden evaluation set:** populate reviewed source documents, expected evidence node IDs, and repeatable metrics.
5. **Break Lab:** implement adversarial fixtures and ensure all traversal limits are tested.
6. **Ingestion adapters:** add PDF and API-spec support behind optional dependencies.
7. **Grounded generation:** add one provider-neutral LLM adapter and citation validation.
8. **Inspector UI:** build the three-panel retrieval trace and graph visualization.
9. **BrainBolt integration:** implement quiz context selection and difficulty tiers against a documented interface.
10. **Portfolio release:** publish benchmark methodology and measured trade-offs before describing results as proven.

## Contributing

Contributions should keep the core understandable and dependency-light. Before adding a dependency, explain which adapter uses it and why it cannot remain optional. Algorithm changes should include unit tests for normal and adversarial inputs. Retrieval changes should be evaluated on the same golden set and report changed metrics rather than only a few hand-picked examples.

Suggested development principles:

- Keep deterministic behavior where practical.
- Validate graph endpoints, vector dimensions, and budget inputs.
- Preserve source metadata through parsing and retrieval.
- Separate retrieval evidence from generated prose.
- Document algorithm complexity and assumptions.
- Do not claim a benchmark improvement unless the benchmark is reproducible.

## License

No license has been selected yet. Until a license is added, all rights remain with the copyright holder and reuse permissions are not granted by default. Choose and add a license before accepting external contributions or publishing the repository for reuse.
