from time import perf_counter
from statistics import mean, median
from rag_engine.generation.pipeline import answer_question
import json
from pathlib import Path

def evaluate_generation_item(item: dict) -> dict:
    start = perf_counter()
    result = answer_question(item["query"])
    latency = perf_counter() - start

    return {
        "id": item["id"],
        "query": item["query"],
        "expected_refusal": not item["answerable"],
        "actual_refusal": result["refused"],
        "answer": result["answer"],
        "citation_ids": [
            c["chunk_id"] for c in result["citations"]
        ],
        "latency_seconds": round(latency, 3)
    }

def citation_recall(
    citation_ids: list[str], relevance: dict
) -> float | None:
    relevant = {key for key, grade in relevance.items() if grade > 0}

    if not relevant:
        return None

    retrieved = set(citation_ids)

    return len(retrieved & relevant) / len(relevant)

def citation_precision(
    citation_ids: list[str], relevance: dict
) -> float | None:
    relevant = {key for key, grade in relevance.items() if grade > 0}
    retrieved = set(citation_ids)

    if not relevant:
        return None

    if not retrieved:
        return 0.0

    return len(retrieved & relevant) / len(retrieved)

def score_generation(item: dict, result: dict) -> dict:
    return {
        **result,
        "correct_refusal": (
            result["expected_refusal"] == result["actual_refusal"]
        ),
        "citation_recall": citation_recall(
            result["citation_ids"], item["relevance"]
        ),
        "citation_precision": citation_precision(
            result["citation_ids"], item["relevance"]
        )
    }

def evaluate_generation_dataset(items: list[dict]) -> list[dict]:
    results = []

    for index, item in enumerate(items, start=1):
        result = evaluate_generation_item(item)
        scored = score_generation(item, result)
        results.append(scored)

        print(
            f"[{index}/{len(items)}] {item['id']} "
            f"refused={scored['actual_refusal']} "
            f"latency={scored['latency_seconds']}s"
        )

    return results

def summarize_generation(results: list[dict]) -> dict:
    summary = {
        "total_questions": len(results),
        "refusal_accuracy": mean(
            r["correct_refusal"] for r in results
        ),
        "median_latency_seconds": median(
            r["latency_seconds"] for r in results
        )
    }

    for metric in ["citation_recall", "citation_precision"]:
        values = [r[metric] for r in results if r[metric] is not None]
        summary[metric] = mean(values) if values else None

    return summary

def main() -> None:
    items = [
        json.loads(line)
        for line in Path("evals/golden.jsonl").read_text().splitlines()
    ]

    results = evaluate_generation_dataset(items)
    output = Path("data/processed/generation_results.jsonl")
    output.parent.mkdir(parents=True, exist_ok=True)

    with output.open("w", encoding="utf-8") as file:
        for result in results:
            file.write(json.dumps(result, ensure_ascii=False) + "\n")
    summary = summarize_generation(results)

    print("\nGeneration evaluation:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()