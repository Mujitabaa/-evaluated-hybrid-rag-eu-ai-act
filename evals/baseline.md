# Retrieval Development Benchmark

Dataset: 25 queries (17 answerable, 8 unanswerable).
Corpus: 1,308 retrieval chunks.
Evaluation cutoff: k=10.

| Method | Recall@10 | MRR@10 | nDCG@10 |
|---|---:|---:|---:|
| Lexical AND | 0.0000 | 0.0000 | 0.0000 |
| Lexical OR | 0.0000 | 0.0000 | 0.0000 |
| Lexical IDF | 0.3529 | 0.1539 | 0.1901 |
| Semantic | 0.4265 | 0.2805 | 0.3066 |
| Hybrid RRF (AND) | 0.4265 | 0.2742 | 0.3043 |
| Hybrid RRF (IDF) | 0.4265 | 0.2279 | 0.2751 |
| Routed Hybrid | 0.6417 | 0.5011 | 0.5320 |

## Findings

- Exact-reference routing significantly improves retrieval.
- IDF improves lexical retrieval but not overall hybrid ranking.
- Paraphrase candidate Recall@30 is 0.5833.
- Relevance labels are not exhaustive.
- Results are development-set measurements, not held-out test results.
- Refusal accuracy and latency are not yet evaluated.
## Milestone 4 Results

| Method | Recall@10 | MRR@10 | nDCG@10 |
|---|---:|---:|---:|
| Hybrid RRF + Reranker | 0.4706 | 0.2843 | 0.3207 |
| Routed Hybrid + Reranker | 0.7005 | 0.5490 | 0.5777 |

Retrieval refusal gate:
- Threshold: 1.0
- Accuracy: 80% (20/25)
- False accepts: 1
- False refusals: 4

Docker optimization:
- Original image disk usage: 19.6 GB
- Optimized CPU-only image: 1.64 GB
- Reduction: approximately 91.6%

Limitations:
- Results use the development dataset.
- Citation validation checks evidence membership, not semantic entailment.
- Full generation evaluation and peak memory benchmarking remain pending.