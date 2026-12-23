from rag_engine.retrieval.pipeline import retrieve_evidence
from rag_engine.generation.prompts import build_prompt
from rag_engine.generation.ollama import generate_draft
from rag_engine.generation.citations import resolve_citations
from rag_engine.generation.schemas import GroundedDraft


def answer_question(query: str, generate=generate_draft) -> dict:
    retrieval = retrieve_evidence(query)
    evidence = retrieval["evidence"]

    if retrieval["refused"]:
        return {"refused": True, "answer": "", "citations": []}

    try:
        if evidence and all(c.get("match_type") == "exact" for c in evidence):
            draft = GroundedDraft(
                refused=False,
                answer="Retrieved excerpts (may not cover the full provision):\n\n"
                + "\n\n".join(c["content"] for c in evidence),
                citation_ids=[c["chunk_id"] for c in evidence]
            )
        else:
            allowed_ids = [c["chunk_id"] for c in evidence]

            draft = generate(
                build_prompt(query, evidence),
                allowed_ids=allowed_ids
            )

        citations = resolve_citations(draft, evidence)

    except ValueError:
        return {"refused": True, "answer": "", "citations": []}

    return {
        "refused": draft.refused,
        "answer": draft.answer,
        "citations": citations
    }