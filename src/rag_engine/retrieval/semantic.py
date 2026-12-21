from psycopg.rows import dict_row

from rag_engine.db import get_connection
from rag_engine.retrieval.embeddings import embed_texts


def search_semantic(query: str, limit: int = 10) -> list[dict]:
    vector = str(embed_texts([query])[0])

    sql = """
        SELECT chunk_id, content, source_url, section_type,
               1 - (embedding <=> %s::vector) AS score
        FROM chunks
        WHERE embedding IS NOT NULL
        ORDER BY embedding <=> %s::vector
        LIMIT %s
    """

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, (vector, vector, limit))
            return cursor.fetchall()