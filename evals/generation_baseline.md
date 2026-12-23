# Generation Evaluation

Dataset: 25 development questions
Model: Qwen2.5-Coder 3B via Ollama
Refusal threshold: 1.0

| Metric | Baseline | Constrained citations |
|---|---:|---:|
| Refusal accuracy | 0.80 | 0.84 |
| Citation recall | 0.4679 | 0.5267 |
| Citation precision | 0.4608 | 0.5196 |
| False refusals | 5 | 4 |
| False acceptances | 0 | 0 |

Dynamic JSON Schema citation constraints resolved the
invalid citation failure observed in question q017.

Limitations: small development dataset, incomplete relevance
labels, and no independent faithfulness evaluation yet.