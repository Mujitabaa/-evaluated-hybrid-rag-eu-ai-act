def reciprocal_rank_fusion(
    rankings: list[list[dict]],
    k: int = 60
) -> list[dict]:
    scores = {}
    documents = {}

    for ranking in rankings:
        for rank, result in enumerate(ranking, start=1):
            chunk_id = result["chunk_id"]

            documents[chunk_id] = result.copy()
            scores[chunk_id] = scores.get(chunk_id, 0) + 1 / (k + rank)

    for chunk_id, score in scores.items():
        documents[chunk_id]["rrf_score"] = score

    return sorted(
        documents.values(),
        key=lambda d: (-d["rrf_score"], d["chunk_id"])
    )