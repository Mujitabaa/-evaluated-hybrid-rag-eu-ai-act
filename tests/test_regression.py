from rag_engine.evaluation.regression import check_regressions


def test_baseline_passes():
    scores = {
        "recall": 0.7005,
        "mrr": 0.5490,
        "ndcg": 0.5777,
        "accuracy": 0.80,
        "false_accepts": 1,
        "false_refusals": 4
    }

    assert check_regressions(scores) == []

def test_regression_detected():
    scores = {
        "recall": 0.65,
        "mrr": 0.5490,
        "ndcg": 0.5777,
        "accuracy": 0.80,
        "false_accepts": 2,
        "false_refusals": 3
    }

    failures = check_regressions(scores)

    assert len(failures) == 2
    assert any("recall" in f for f in failures)
    assert any("false_accepts" in f for f in failures)