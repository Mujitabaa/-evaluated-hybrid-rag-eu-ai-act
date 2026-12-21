import json
from pathlib import Path
from .corpus import build_corpus
from .chunking import load_tokenizer, prepare_corpus


def main():
    tokenizer, limit = load_tokenizer()
    chunks = build_corpus(Path("data/raw"))
    prepared = prepare_corpus(chunks, tokenizer, limit - 36)

    output = Path("data/processed/chunks.jsonl")

    with output.open("w", encoding="utf-8") as file:
        for chunk in prepared:
            file.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"Exported {len(prepared)} chunks to {output}")


if __name__ == "__main__":
    main()