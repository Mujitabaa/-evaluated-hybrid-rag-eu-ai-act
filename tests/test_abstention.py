import pytest

from rag_engine.retrieval.abstention import should_refuse


@pytest.mark.parametrize("results, expected", [
    ([], True),
    ([{"match_type": "exact"}], False),
    ([{"reranker_score": 0.5}], True),
    ([{"reranker_score": 1.0}], False),
    ([{"reranker_score": 4.0}], False),
    ([{}], True),
    ([{"reranker_score": float("nan")}], True),
])
def test_refusal_gate(results, expected):
    assert should_refuse(results) == expected