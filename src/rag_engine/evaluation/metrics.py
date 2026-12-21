from math import log2

def recall_at_k(
    ranked_ids: list[str],
    relevance: dict[str, int],
    k: int = 10
) -> float:
    relevant = {cid for cid, grade in relevance.items() if grade > 0}

    if not relevant:
        raise ValueError("Recall requires relevant documents")

    retrieved = set(ranked_ids[:k])

    return len(relevant & retrieved) / len(relevant)

def reciprocal_rank(
    ranked_ids: list[str],
    relevance: dict[str, int],
    k: int = 10
) -> float:
    for rank, chunk_id in enumerate(ranked_ids[:k], start=1):
        if relevance.get(chunk_id, 0) > 0:
            return 1 / rank

    return 0.0

def dcg(grades: list[int], k: int = 10) -> float:
    return sum(
        (2**grade - 1) / log2(rank + 1)
        for rank, grade in enumerate(grades[:k], start=1)
    )

def ndcg_at_k(
    ranked_ids: list[str],
    relevance: dict[str, int],
    k: int = 10
) -> float:
    actual = [relevance.get(cid, 0) for cid in ranked_ids[:k]]
    ideal = sorted(relevance.values(), reverse=True)

    ideal_score = dcg(ideal, k)

    if ideal_score == 0:
        return 0.0

    return dcg(actual, k) / ideal_score