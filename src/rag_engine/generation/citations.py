from rag_engine.generation.schemas import GroundedDraft


def resolve_citations(
    draft: GroundedDraft,
    evidence: list[dict]
) -> list[dict]:
    available = {item["chunk_id"]: item for item in evidence}
    citations = []

    for chunk_id in dict.fromkeys(draft.citation_ids):
        if chunk_id not in available:
            raise ValueError(f"Unknown citation: {chunk_id}")

        item = available[chunk_id]

        citations.append({
            "chunk_id": chunk_id,
            "source_url": item["source_url"],
            "excerpt": item["content"]
        })

    return citations