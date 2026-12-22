from functools import lru_cache
from rag_engine.retrieval.hybrid import search_hybrid
from sentence_transformers import CrossEncoder

MODEL_ID = "cross-encoder/ms-marco-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_reranker() -> CrossEncoder:
    return CrossEncoder(MODEL_ID, device="cpu")

def rerank(query: str, candidates: list[dict], limit: int = 10) -> list[dict]:
    if not candidates:
        return []

    pairs = [(query, c["content"]) for c in candidates]

    scores = get_reranker().predict(
        pairs,
        batch_size=8,
        show_progress_bar=False
    )

    results = [
        {**candidate, "reranker_score": float(score)}
        for candidate, score in zip(candidates, scores, strict=True)
    ]

    return sorted(
        results,
        key=lambda r: (-r["reranker_score"], r["chunk_id"])
    )[:limit]

def search_reranked(
    query: str,
    limit: int = 10,
    candidate_limit: int = 30
) -> list[dict]:
    candidates = search_hybrid(
        query,
        limit=candidate_limit,
        candidate_limit=candidate_limit
    )

    return rerank(query, candidates, limit=limit)