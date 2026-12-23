import pytest
from rag_engine.generation.schemas import GroundedDraft
from rag_engine.generation import pipeline


def test_exact_reference_bypasses_llm(monkeypatch):
    evidence = [{
        "chunk_id": "A",
        "content": "Example legal provision.",
        "source_url": "https://example.com",
        "match_type": "exact"
    }]

    monkeypatch.setattr(pipeline, "retrieve_evidence", lambda query: {
        "refused": False,
        "evidence": evidence
    })

    def generate(prompt, allowed_ids=None):
        pytest.fail("LLM should not be called")

    result = pipeline.answer_question("Article 1", generate=generate)

    assert result["refused"] is False
    assert result["citations"][0]["chunk_id"] == "A"

def test_pipeline_rejects_invented_citation(monkeypatch):
    evidence = [{
        "chunk_id": "A",
        "content": "Example evidence.",
        "source_url": "https://example.com"
    }]

    monkeypatch.setattr(pipeline, "retrieve_evidence", lambda query: {
        "refused": False,
        "evidence": evidence
    })

    def generate(prompt, allowed_ids=None):
        return GroundedDraft(
            refused=False,
            answer="Example answer",
            citation_ids=["invented_id"]
        )

    result = pipeline.answer_question("Example question", generate=generate)

    assert result["refused"] is True
    assert result["citations"] == []
    assert result["answer"] == ""

def test_pipeline_passes_allowed_citations(monkeypatch):
    evidence = [{
        "chunk_id": "A",
        "content": "Example evidence.",
        "source_url": "https://example.com"
    }]

    monkeypatch.setattr(pipeline, "retrieve_evidence", lambda query: {
        "refused": False,
        "evidence": evidence
    })

    def generate(prompt, allowed_ids=None):
        assert allowed_ids == ["A"]
        return GroundedDraft(
            refused=False,
            answer="Example answer",
            citation_ids=["A"]
        )

    result = pipeline.answer_question("Example question", generate=generate)
    assert result["refused"] is False
    assert result["citations"][0]["chunk_id"] == "A"