import pytest

from rag_engine.evaluation.metrics import (
    recall_at_k, reciprocal_rank, ndcg_at_k
)


def test_recall_at_k():
    relevance = {"A": 2, "B": 1, "C": 2, "D": 2}
    assert recall_at_k(["A", "X", "B"], relevance, 3) == 0.5


def test_reciprocal_rank():
    assert reciprocal_rank(["X", "Y", "A"], {"A": 2}) == pytest.approx(1 / 3)


def test_ndcg_perfect_ranking():
    assert ndcg_at_k(["A", "B"], {"A": 2, "B": 1}) == 1.0


def test_ndcg_no_matches():
    assert ndcg_at_k(["X", "Y"], {"A": 2}) == 0.0