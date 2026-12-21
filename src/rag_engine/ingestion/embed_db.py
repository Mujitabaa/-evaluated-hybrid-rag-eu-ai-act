import psycopg
from rag_engine.retrieval.embeddings import embed_texts, format_embedding_text
from rag_engine.db import get_connection

def store_embedding(
    conn: psycopg.Connection,
    chunk_id: str,
    embedding: list[float]
) -> int:
    if len(embedding) != 384:
        raise ValueError("Expected 384 dimensions")

    result = conn.execute(
        """
        UPDATE chunks
        SET embedding = %s::vector
        WHERE chunk_id = %s
        AND embedding IS NULL
        """,
        (str(embedding), chunk_id)
    )

    return result.rowcount

def fetch_pending_chunks(
    conn: psycopg.Connection,
    batch_size: int = 16
) -> list:
    return conn.execute(
        """
        SELECT chunk_id, metadata
        FROM chunks
        WHERE embedding IS NULL
        ORDER BY id
        LIMIT %s
        """,
        (batch_size,)
    ).fetchall()

def process_batch(conn: psycopg.Connection) -> int:
    rows = fetch_pending_chunks(conn)

    if not rows:
        return 0

    texts = [format_embedding_text(metadata) for _, metadata in rows]
    embeddings = embed_texts(texts)

    updated = 0

    for (chunk_id, _), embedding in zip(rows, embeddings, strict=True):
        updated += store_embedding(conn, chunk_id, embedding)

    return updated

def main() -> None:
    total = 0

    with get_connection() as conn:
        while True:
            updated = process_batch(conn)

            if updated == 0:
                break

            conn.commit()
            total += updated
            print(f"Embedded {total} new chunks", flush=True)

    print(f"Finished. Total new embeddings: {total}")


if __name__ == "__main__":
    main()