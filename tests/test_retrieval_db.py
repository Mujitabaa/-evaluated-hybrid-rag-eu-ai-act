import os
import pytest
from rag_engine.retrieval import semantic
from rag_engine.db import get_connection
from rag_engine.retrieval.lexical import search_lexical
from rag_engine.retrieval.hybrid import search_hybrid
from rag_engine.evaluation.runner import evaluate_query
from rag_engine.retrieval.lexical import search_exact_reference
from rag_engine.retrieval.pipeline import retrieve_evidence

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_DB_TESTS") != "1", reason="Requires test database"
)


@pytest.fixture
def seeded_db(monkeypatch):
    monkeypatch.setenv("POSTGRES_DB", "rag_test_db")

    with get_connection() as conn:
        assert conn.execute("SELECT current_database()").fetchone()[0] == "rag_test_db"

        conn.execute("DELETE FROM chunks WHERE document_id = 'test-fixture'")
        conn.execute("""
            INSERT INTO chunks (chunk_id, document_id, section_type, content, source_url)
            VALUES
            ('A', 'test-fixture', 'article', 'Solar panels generate electricity.', 'https://example.com'),
            ('B', 'test-fixture', 'article', 'Pasta requires boiling water.', 'https://example.com')
        """)


def test_lexical_retrieval(seeded_db):
    results = search_lexical("solar panels")
    assert [r["chunk_id"] for r in results] == ["A"]

@pytest.fixture
def seeded_vectors(seeded_db, monkeypatch):
    vector_a = [1.0, 0.0] + [0.0] * 382
    vector_b = [0.0, 1.0] + [0.0] * 382

    with get_connection() as conn:
        for chunk_id, vector in [("A", vector_a), ("B", vector_b)]:
            conn.execute(
                "UPDATE chunks SET embedding = %s::vector WHERE chunk_id = %s",
                (str(vector), chunk_id)
            )

    monkeypatch.setattr(semantic, "embed_texts", lambda texts: [vector_a])


def test_semantic_retrieval(seeded_vectors):
    results = semantic.search_semantic("Example query", limit=2)

    assert [r["chunk_id"] for r in results] == ["A", "B"]
    assert results[0]["score"] == pytest.approx(1.0)
    assert results[1]["score"] == pytest.approx(0.0)

def test_hybrid_regression(seeded_vectors):
    item = {
        "query": "solar panels",
        "answerable": True,
        "relevance": {"A": 2}
    }

    scores = evaluate_query(item, search_hybrid, k=1)

    assert scores == {
        "recall": 1.0,
        "rr": 1.0,
        "ndcg": 1.0
    }

def test_exact_reference(seeded_db):
    with get_connection() as conn:
        conn.execute("""
            UPDATE chunks
            SET metadata = '{"article_id": "art_1"}'::jsonb
            WHERE chunk_id = 'A'
        """)

    results = search_exact_reference("Article 1")

    assert [r["chunk_id"] for r in results] == ["A"]
    assert results[0]["match_type"] == "exact"
    assert search_exact_reference("Article 9999") == []

def test_refusal_regression(seeded_db):
    result = retrieve_evidence("Article 9999")

    assert result["refused"] is True
    assert result["reason"] == "insufficient_evidence"
    assert result["evidence"] == []