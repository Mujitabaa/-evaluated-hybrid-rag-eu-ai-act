from statistics import mean
from rag_engine.evaluation.metrics import (
    recall_at_k, reciprocal_rank, ndcg_at_k
)


def evaluate_query(item: dict, retrieve, k: int = 10) -> dict:
    if not item["answerable"]:
        raise ValueError("Expected an answerable query")

    results = retrieve(item["query"], limit=k)
    ids = [r["chunk_id"] for r in results]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate retrieved IDs")

    relevance = item["relevance"]

    return {
        "recall": recall_at_k(ids, relevance, k),
        "rr": reciprocal_rank(ids, relevance, k),
        "ndcg": ndcg_at_k(ids, relevance, k)
    }

def evaluate_dataset(
    items: list[dict],
    retrieve,
    k: int = 10
) -> list[dict]:
    results = []

    for item in items:
        if not item["answerable"]:
            continue

        scores = evaluate_query(item, retrieve, k)

        results.append({
            "id": item["id"],
            "category": item["category"],
            **scores
        })

    return results

def summarize(results: list[dict]) -> dict[str, float]:
    if not results:
        raise ValueError("No evaluation results")

    return {
        "recall": mean(r["recall"] for r in results),
        "mrr": mean(r["rr"] for r in results),
        "ndcg": mean(r["ndcg"] for r in results)
    }