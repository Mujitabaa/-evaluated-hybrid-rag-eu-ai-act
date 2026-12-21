import argparse

from rag_engine.retrieval.hybrid import search


def main() -> None:
    parser = argparse.ArgumentParser(description="Hybrid RAG search")
    parser.add_argument("query")
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()

    results = search(args.query, limit=args.limit)

    for rank, result in enumerate(results, start=1):
        print(f"\n{rank}. {result['chunk_id']}")
        print(result["content"][:250])
        print(result["source_url"])

    print(f"\nTotal results: {len(results)}")


if __name__ == "__main__":
    main()