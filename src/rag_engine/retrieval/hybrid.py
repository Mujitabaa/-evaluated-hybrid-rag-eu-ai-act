from rag_engine.retrieval.lexical import search_lexical
from rag_engine.retrieval.semantic import search_semantic
from rag_engine.retrieval.fusion import reciprocal_rank_fusion
import re
from rag_engine.retrieval.lexical import search_exact_reference

def search_hybrid(
    query: str,
    limit: int = 10,
    candidate_limit: int = 30,
    lexical_retrieve=search_lexical
) -> list[dict]:
    lexical = lexical_retrieve(query, limit=candidate_limit)
    semantic = search_semantic(query, limit=candidate_limit)

    fused = reciprocal_rank_fusion([lexical, semantic])

    return fused[:limit]

def search(
    query: str,
    limit: int = 10,
    retrieve=search_hybrid
) -> list[dict]:
    pattern = r"article\s+\d+[a-z]?|annex\s+[ivxlcdm]+"

    if re.fullmatch(pattern, query.strip(), re.I):
        return search_exact_reference(query, limit=limit)

    return retrieve(query, limit=limit)