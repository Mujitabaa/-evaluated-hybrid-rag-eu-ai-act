from rag_engine.retrieval.hybrid import search
from rag_engine.retrieval.reranker import search_reranked
from rag_engine.retrieval.abstention import should_refuse


def retrieve_evidence(query: str, limit: int = 5) -> dict:
    results = search(query, limit=limit, retrieve=search_reranked)

    if should_refuse(results):
        return {
            "refused": True,
            "reason": "insufficient_evidence",
            "evidence": []
        }

    return {
        "refused": False,
        "reason": None,
        "evidence": results
    }