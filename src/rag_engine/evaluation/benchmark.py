import json
from pathlib import Path
from functools import partial
from rag_engine.retrieval.reranker import search_reranked
from rag_engine.evaluation.runner import evaluate_dataset, summarize
from rag_engine.retrieval.lexical import (
    search_lexical,
    search_lexical_relaxed,
    search_lexical_idf
)
from rag_engine.retrieval.semantic import search_semantic
from rag_engine.retrieval.hybrid import search_hybrid, search


def main() -> None:
    items = [json.loads(x) for x in Path("evals/golden.jsonl").read_text().splitlines()]

    methods = {
        "Lexical AND": search_lexical,
        "Lexical OR": search_lexical_relaxed,
        "Lexical IDF": search_lexical_idf,
        "Semantic": search_semantic,
        "Hybrid RRF (AND)": search_hybrid,
        "Hybrid RRF (IDF)": partial(
            search_hybrid,
            lexical_retrieve=search_lexical_idf
        ),
        "Routed Hybrid": search,
        "Hybrid RRF + Reranker": search_reranked,
        "Routed Hybrid + Reranker": partial(
            search,
            retrieve=search_reranked
        )
    }

    for name, retrieve in methods.items():
        results = evaluate_dataset(items, retrieve)

        print(f"\n{name}")

        for category in ["all", "exact_reference", "paraphrase"]:
            subset = [
                r for r in results
                if category == "all" or r["category"] == category
            ]

            scores = summarize(subset)
            print(category, {k: round(v, 4) for k, v in scores.items()})


if __name__ == "__main__":
    main()