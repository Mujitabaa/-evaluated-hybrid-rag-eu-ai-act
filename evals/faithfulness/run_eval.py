import json
from pathlib import Path
from deepeval.models import OllamaModel
from deepeval.metrics import FaithfulnessMetric
from deepeval.test_case import LLMTestCase
from deepeval.metrics import AnswerRelevancyMetric

ROOT = Path(__file__).resolve().parents[2]


def read_jsonl(path: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
    ]


def load_grounded_cases() -> list[dict]:
    chunks = read_jsonl(ROOT / "data/processed/chunks.jsonl")
    results = read_jsonl(ROOT / "data/processed/generation_results.jsonl")

    lookup = {c["chunk_id"]: c["content"] for c in chunks}

    return [
        {**r, "cited_context": [lookup[c] for c in r["citation_ids"]]}
        for r in results if not r["actual_refusal"]
    ]

def score_faithfulness(case: dict, judge: OllamaModel) -> dict:
    metric = FaithfulnessMetric(
        model=judge,
        async_mode=False,
        eval_mode="llm",
        truths_extraction_limit=5
)

    test_case = LLMTestCase(
        input=case["query"],
        actual_output=case["answer"],
        retrieval_context=case["cited_context"]
    )

    metric.measure(test_case)

    return {
        "id": case["id"],
        "faithfulness": metric.score,
        "reason": metric.reason
    }

def score_relevancy(case: dict, judge: OllamaModel) -> dict:
    metric = AnswerRelevancyMetric(
        model=judge,
        async_mode=False,
        eval_mode="llm"
    )

    test_case = LLMTestCase(
        input=case["query"],
        actual_output=case["answer"]
    )

    metric.measure(test_case)

    return {
        "id": case["id"],
        "relevancy": metric.score,
        "reason": metric.reason
    }

def main(metric_name: str = "faithfulness") -> None:
    evaluate = {
        "faithfulness": score_faithfulness,
        "relevancy": score_relevancy
    }[metric_name]

    judge = OllamaModel(
        model="qwen2.5-coder:3b",
        base_url="http://127.0.0.1:11434",
        temperature=0,
        generation_kwargs={"num_ctx": 4096, "num_predict": 512}
    )

    golden = read_jsonl(ROOT / "evals/golden.jsonl")
    ids = {g["id"] for g in golden if g["category"] != "exact_reference"}
    cases = [c for c in load_grounded_cases() if c["id"] in ids]

    output = ROOT / f"data/processed/{metric_name}_results.jsonl"

    with output.open("w", encoding="utf-8") as file:
        for index, case in enumerate(cases, start=1):
            try:
                result = evaluate(case, judge)
            except Exception as exc:
                result = {"id": case["id"], metric_name: None, "error": str(exc)}

            file.write(json.dumps(result) + "\n")
            file.flush()
            print(f"[{index}/{len(cases)}]", result)


if __name__ == "__main__":
    main()