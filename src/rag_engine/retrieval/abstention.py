from math import isfinite

DEFAULT_THRESHOLD = 1.0


def should_refuse(
    results: list[dict],
    threshold: float = DEFAULT_THRESHOLD
) -> bool:
    if not results:
        return True

    top = results[0]

    if top.get("match_type") == "exact":
        return False

    score = top.get("reranker_score")

    return score is None or not isfinite(score) or score < threshold