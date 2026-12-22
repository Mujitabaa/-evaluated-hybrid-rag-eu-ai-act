import pytest

from rag_engine.retrieval.fusion import reciprocal_rank_fusion


def test_rrf_combines_rankings():
    lexical = [{"chunk_id": x} for x in ["A", "B", "C"]]
    semantic = [{"chunk_id": x} for x in ["B", "D", "A"]]

    results = reciprocal_rank_fusion([lexical, semantic])

    assert [r["chunk_id"] for r in results] == ["B", "A", "D", "C"]
    assert results[0]["rrf_score"] == pytest.approx(1 / 62 + 1 / 61)


def test_rrf_empty_rankings():
    assert reciprocal_rank_fusion([[], []]) == []