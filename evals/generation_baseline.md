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

## Faithfulness Evaluation

- Framework: DeepEval 4.3.7
- Judge: Qwen2.5-Coder 3B via Ollama
- Evaluated LLM-generated answers: 8
- Mean faithfulness: 0.9583
- Execution failures: 0
- Maximum extracted truths: 5

Evaluation used cited passages as supporting context.

Manual review of q016 identified an incorrect judge penalty:
the answer was supported, but the judge penalized an omitted
adoption date that was not requested by the question.

The original automated score is retained. The judge shares
the generation model, and results are exploratory rather
than independent evidence of factual accuracy.

## Answer Relevancy and Failure Analysis

- Evaluated LLM-generated answers: 8
- Mean automated answer relevancy: 0.75
- Execution failures: 0

| Question | Observed failure |
|---|---|
| q003 | Relevant short answer incorrectly penalized |
| q013 | Correct category identification incorrectly penalized |
| q012 | Related evidence cited, but specific condition missed |
| q017 | Valid citation, potentially incomplete answer |

The local judge occasionally produced explanations inconsistent
with its numerical scores. Automated metrics therefore require
manual review and must not be interpreted as legal accuracy.