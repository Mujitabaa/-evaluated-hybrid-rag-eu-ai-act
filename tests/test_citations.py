import pytest

from rag_engine.generation.schemas import GroundedDraft
from rag_engine.generation.citations import resolve_citations


def test_valid_citation():
    evidence = [{
        "chunk_id": "A",
        "source_url": "https://example.com",
        "content": "Supporting evidence"
    }]

    draft = GroundedDraft(refused=False, answer="Answer", citation_ids=["A"])

    assert resolve_citations(draft, evidence)[0]["source_url"] == "https://example.com"


def test_invented_citation():
    draft = GroundedDraft(refused=False, answer="Answer", citation_ids=["X"])

    with pytest.raises(ValueError, match="Unknown citation"):
        resolve_citations(draft, [])