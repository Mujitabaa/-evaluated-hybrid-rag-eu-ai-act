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