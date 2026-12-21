from psycopg.types.json import Jsonb
import json
from pathlib import Path
from rag_engine.db import get_connection

def to_database_row(chunk: dict) -> tuple:
    return (
        chunk["chunk_id"],
        chunk["document_id"],
        chunk["section_type"],
        chunk.get("chapter_id"),
        chunk.get("article_number"),
        chunk.get("paragraph"),
        chunk["content"],
        chunk["source_url"],
        Jsonb(chunk)
    )

INSERT_CHUNK = """
INSERT INTO chunks (
    chunk_id, document_id, section_type,
    chapter, article, paragraph,
    content, source_url, metadata
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (chunk_id) DO NOTHING;
"""


def insert_chunk(conn, chunk: dict) -> int:
    result = conn.execute(INSERT_CHUNK, to_database_row(chunk))
    return result.rowcount

def load_jsonl(path: Path) -> int:
    inserted = 0

    with get_connection() as conn:
        with path.open(encoding="utf-8") as file:
            for line in file:
                chunk = json.loads(line)
                inserted += insert_chunk(conn, chunk)

    return inserted


if __name__ == "__main__":
    count = load_jsonl(Path("data/processed/chunks.jsonl"))
    print(f"Inserted {count} chunks")