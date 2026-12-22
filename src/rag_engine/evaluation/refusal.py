from rag_engine.retrieval.pipeline import retrieve_evidence


def evaluate_refusal(items: list[dict]) -> dict:
    false_accepts = 0
    false_refusals = 0

    for item in items:
        result = retrieve_evidence(item["query"])
        refused = result["refused"]

        if not item["answerable"] and not refused:
            false_accepts += 1

        if item["answerable"] and refused:
            false_refusals += 1

    return {
        "accuracy": 1 - (false_accepts + false_refusals) / len(items),
        "false_accepts": false_accepts,
        "false_refusals": false_refusals
    }