# ActLens AI

### Evaluated Hybrid RAG & Grounding Engine

[![ActLens CI](https://github.com/Mujitabaa/-evaluated-hybrid-rag-eu-ai-act/actions/workflows/ci.yml/badge.svg)](https://github.com/Mujitabaa/-evaluated-hybrid-rag-eu-ai-act/actions)

A local-first AI research assistant for querying complex regulatory
documents with traceable citations and evidence-based refusal.

ActLens uses the EU AI Act as a benchmark corpus to investigate
retrieval quality, grounded generation, and automated evaluation.

## Key Features

- Structure-aware ingestion of articles, recitals and annexes.
- Hybrid PostgreSQL full-text and pgvector semantic retrieval.
- Reciprocal Rank Fusion and cross-encoder reranking.
- Constrained citation generation and confidence-based abstention.
- Responsive web interface, FastAPI, Docker, 33 automated tests and GitHub Actions CI.
- Reproducible retrieval and generation evaluation benchmarks.

## System Architecture

```mermaid
flowchart TD
    A["EUR-Lex HTML Corpus"] --> B["Structure-aware ETL"]
    B --> C["Token-aware chunking"]
    C --> D["PostgreSQL + pgvector"]

    Q["User query"] --> R{"Exact reference?"}
    R -->|Yes| E["Metadata lookup"]
    R -->|No| L["Lexical retrieval"]
    R -->|No| S["Semantic retrieval"]
    D --> E
    D --> L
    D --> S

    L --> F["Reciprocal Rank Fusion"]
    S --> F
    F --> X["Cross-encoder reranker"]
    X --> G{"Evidence accepted?"}
    E --> G
    G -->|No| N["Refusal"]
    G -->|Yes, exact| V["Retrieved excerpts"]
    G -->|Yes, semantic| M["Local LLM"]
    M --> K["Citation validation"]
    V --> K
    K --> J["Structured JSON response"]
    K -->|Invalid| N
```

## Technical Stack

| Component | Technology |
|---|---|
| Language | Python 3.13 |
| Dependency management | uv |
| Database | PostgreSQL 17 + pgvector |
| Lexical retrieval | PostgreSQL full-text search + GIN |
| Semantic retrieval | HNSW + all-MiniLM-L6-v2 |
| Rank fusion | Reciprocal Rank Fusion (k=60) |
| Reranker | cross-encoder/ms-marco-MiniLM-L6-v2 |
| Generation | Qwen2.5-Coder 3B via Ollama |
| Backend | FastAPI + Pydantic |
| Infrastructure | Docker Compose |
| Testing and CI | pytest + GitHub Actions |
| Generation evaluation | DeepEval (isolated Python 3.12 environment) |

## Benchmark Corpus

ActLens is benchmarked on English-language EU AI Act documents
obtained from EUR-Lex.

| Source content | Count |
|---|---:|
| Parsed articles | 119 |
| Parsed annexes | 14 |
| Parsed recitals | 180 |
| Structure-aware source chunks | 1,154 |
| Token-aware retrieval chunks | 1,308 |

Articles and annexes are drawn from the consolidated text dated
27 July 2026. Recitals are drawn from the original 2024 publication.

Each retrieval chunk preserves source identifiers and a citation
URL. Oversized sections are split along structural and textual
boundaries rather than fixed character lengths.

Source documents are versioned snapshots, not a live legal feed.

## Retrieval Benchmark

Development dataset: 25 questions, including 17 answerable
and 8 unanswerable queries. Retrieval cutoff: k=10.

| Retrieval method | Recall@10 | MRR@10 | nDCG@10 |
|---|---:|---:|---:|
| Lexical AND | 0.0000 | 0.0000 | 0.0000 |
| Lexical OR | 0.0000 | 0.0000 | 0.0000 |
| Lexical IDF | 0.3529 | 0.1539 | 0.1901 |
| Semantic | 0.4265 | 0.2805 | 0.3066 |
| Hybrid RRF (AND) | 0.4265 | 0.2742 | 0.3043 |
| Hybrid RRF (IDF) | 0.4265 | 0.2279 | 0.2751 |
| Routed Hybrid | 0.6417 | 0.5011 | 0.5320 |
| Hybrid + Reranker | 0.4706 | 0.2843 | 0.3207 |
| **Routed Hybrid + Reranker** | **0.7005** | **0.5490** | **0.5777** |

Exact-reference routing and cross-encoder reranking produced
the strongest overall results on this development dataset.

Full analysis: [Retrieval benchmark](evals/baseline.md).

## Generation Evaluation

| Metric | Baseline | Constrained citations |
|---|---:|---:|
| End-to-end refusal accuracy | 80% | 84% |
| Label-based citation recall | 46.79% | 52.67% |
| Label-based citation precision | 46.08% | 51.96% |
| False refusals | 5 | 4 |
| False acceptances | 0 | 0 |

Dynamic JSON Schema constraints improved citation selection
while retaining independent citation validation.

### Exploratory LLM-as-a-judge Evaluation

| Metric | Score |
|---|---:|
| Automated faithfulness | 95.83% |
| Automated answer relevancy | 75% |

DeepEval evaluated eight LLM-generated answers using a local
3B judge. Manual review identified judge inconsistencies and
incomplete answers, so these scores are not independent
measures of factual or legal accuracy.

Full analysis: [Generation evaluation](evals/generation_baseline.md).

## Performance

Benchmarked locally on a MacBook Air M1 with 8 GB unified memory.

| Containerized API request | Median latency |
|---|---:|
| Exact article lookup | 35 ms |
| Nonexistent reference refusal | 15 ms |
| LLM-generated answer | 6.59 s |

| Resource | Measured usage |
|---|---:|
| API container memory | 519.4 MiB |
| PostgreSQL container memory | 68.3 MiB |
| Original Docker image | 19.6 GB |
| Optimized CPU-only Docker image | 1.64 GB |

Removing unnecessary CUDA dependencies and optimizing dependency
installation reduced image disk usage by approximately 91.6%.

Latency measurements use three sequential repetitions per request.
Memory is a post-inference snapshot and excludes host Ollama usage.

Full analysis: [Performance benchmark](evals/performance.md).

## Getting Started

### Prerequisites

- Python 3.13 and uv
- Docker with Docker Compose
- Ollama
- Git

### Clone and configure

```bash
git clone https://github.com/Mujitabaa/-evaluated-hybrid-rag-eu-ai-act.git actlens
cd actlens
uv sync --locked
cp .env.example .env
```

Set `POSTGRES_PASSWORD` in `.env` before starting the database.
Never commit this file.

### Obtain the source corpus

Save the English HTML documents from EUR-Lex into `data/raw/`:

- [Consolidated text](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02024R1689-20260727) as `eu_ai_act_2026-07-27.html`
- [Original 2024 text](https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32024R1689) as `eu_ai_act_2024_original.html`

Raw documents are excluded from Git. Manual download is supported
because automated requests to EUR-Lex may return empty responses.

### Build the search index

```bash
docker compose up -d postgres
docker compose exec postgres pg_isready -U rag_user -d rag_db

uv run python -m rag_engine.ingestion.export
uv run python -m rag_engine.ingestion.load_db
uv run python -m rag_engine.ingestion.embed_db
```

Wait until PostgreSQL is ready before running ingestion.
Embedding generation downloads the model weights on first use.

### Start the application

Ensure Ollama is running locally, then execute:

```bash
ollama pull qwen2.5-coder:3b
docker compose up -d --build api
```

Interactive API documentation: [Swagger UI](http://127.0.0.1:8000/docs).

### Web interface

Once the Docker Compose services are running, open
[ActLens AI](http://127.0.0.1:8000/) in your browser.

The interface supports:

- Natural-language questions and exact legal references.
- Progressive answer rendering and animated loading feedback.
- Expandable evidence passages with official EUR-Lex links.
- Explicit refusal messages for unsupported questions.
- Suggested research questions.
- Responsive, accessible dark-themed design.

The frontend uses HTML, CSS and JavaScript served directly by
FastAPI, without requiring a separate frontend server.

Answer animations display completed, validated responses rather
than streaming unvalidated model output.

### Example request

```bash
curl -X POST http://127.0.0.1:8000/ask \
    -H "Content-Type: application/json" \
    -d '{"query":"Article 32"}'
```

## Reproduce the Evaluation

After ingesting the benchmark corpus and generating embeddings:

```bash
# Compare retrieval methods
uv run python -m rag_engine.evaluation.benchmark

# Check retrieval and refusal regressions
uv run python -m rag_engine.evaluation.regression

# Evaluate complete generated responses
uv run python -m rag_engine.evaluation.generation_eval
```

### Isolated DeepEval experiments

```bash
cd evals/faithfulness
uv sync --locked
uv run python run_eval.py
uv run python -c "from run_eval import main; main('relevancy')"
```

These experiments use the locally saved generation results.
Ollama must be running with the Qwen2.5-Coder 3B model installed.

DeepEval runs independently of the main application's dependencies.

## Testing and CI

Run unit tests:

```bash
uv run --locked pytest -q
```

Database integration tests require a separate test database.
For first-time test setup:

```bash
docker compose exec postgres createdb -U rag_user rag_test_db
docker compose exec -T postgres psql -U rag_user -d rag_test_db \
    -v ON_ERROR_STOP=1 < docker/init/01_extensions.sql
docker compose exec -T postgres psql -U rag_user -d rag_test_db \
    -v ON_ERROR_STOP=1 < docker/init/02_schema.sql

RUN_DB_TESTS=1 uv run --locked pytest -q
```

The full suite contains 33 automated tests, covering retrieval,
ranking metrics, grounding, API validation and database integration.

GitHub Actions runs the suite in an isolated Linux environment.
Branch rules require successful CI checks before merging into main.

Full-corpus quality regression checks run locally.

## Known Limitations

- The 25-question development dataset is small and not held out.
- Relevance labels may omit genuinely relevant passages.
- Paraphrased questions can fail retrieval or abstention.
- Citation validation checks evidence membership, not entailment.
- The lightweight 3B model can produce incomplete answers.
- Local LLM judge scores require manual verification.
- Source documents are static snapshots, not continuously updated.
- Provision-specific effective dates are not fully modelled.
- Exact-reference responses may contain only partial excerpts.
- Authentication and concurrent-load testing are not implemented.

## Future Improvements

- Expand independently reviewed evaluation datasets.
- Benchmark larger and alternative generation models.
- Train and evaluate an ML-based abstention classifier.
- Add German-language and cross-lingual retrieval support.
- Automate source updates and document version tracking.
- Add automated browser-level interaction tests and further accessibility improvements.

## Disclaimer

This project is for research and educational purposes.
It does not provide legal advice.