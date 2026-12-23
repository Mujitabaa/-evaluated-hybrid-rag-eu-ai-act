import json
from pathlib import Path
from functools import partial

from rag_engine.evaluation.runner import evaluate_dataset, summarize
from rag_engine.evaluation.refusal import evaluate_refusal
from rag_engine.retrieval.hybrid import search
from rag_engine.retrieval.reranker import search_reranked

MINIMUM_SCORES = {
    "recall": 0.7005,
    "mrr": 0.5490,
    "ndcg": 0.5777,
    "accuracy": 0.80
}

MAXIMUM_ERRORS = {
    "false_accepts": 1,
    "false_refusals": 4
}

def check_regressions(scores: dict) -> list[str]:
    failures = []

    for metric, minimum in MINIMUM_SCORES.items():
        actual = round(scores[metric], 4)

        if actual < minimum:
            failures.append(f"{metric}: {actual} below {minimum}")

    for metric, maximum in MAXIMUM_ERRORS.items():
        actual = scores[metric]

        if actual > maximum:
            failures.append(f"{metric}: {actual} exceeds {maximum}")

    return failures

def collect_scores(items: list[dict]) -> dict:
    retrieve = partial(search, retrieve=search_reranked)

    retrieval_scores = summarize(
        evaluate_dataset(items, retrieve)
    )

    refusal_scores = evaluate_refusal(items)

    return {**retrieval_scores, **refusal_scores}

def main() -> None:
    items = [
        json.loads(line)
        for line in Path("evals/golden.jsonl").read_text().splitlines()
    ]

    scores = collect_scores(items)
    failures = check_regressions(scores)

    print(json.dumps(scores, indent=2))

    if failures:
        for failure in failures:
            print("REGRESSION:", failure)

        raise SystemExit(1)

    print("All regression checks passed.")


if __name__ == "__main__":
    main()