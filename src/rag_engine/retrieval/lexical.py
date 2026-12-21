from psycopg.rows import dict_row
from rag_engine.db import get_connection
import re

def search_lexical(query: str, limit: int = 10) -> list[dict]:
    sql = """
        SELECT chunk_id, content, source_url, section_type,
               ts_rank_cd(search_vector, plainto_tsquery('english', %s)) AS score
        FROM chunks
        WHERE search_vector @@ plainto_tsquery('english', %s)
        ORDER BY score DESC, chunk_id
        LIMIT %s;
    """

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, (query, query, limit))
            return cursor.fetchall()

def search_exact_reference(query: str, limit: int = 10) -> list[dict]:
    article = re.fullmatch(r"article\s+(\d+[a-z]?)", query.strip(), re.I)
    annex = re.fullmatch(r"annex\s+([ivxlcdm]+)", query.strip(), re.I)

    if not article and not annex:
        return []

    article_ref = f"art_{article.group(1).lower()}" if article else None
    annex_ref = f"anx_{annex.group(1).upper()}" if annex else None

    sql = """
        SELECT chunk_id, content, source_url, section_type,
               1.0::float AS score, 'exact' AS match_type
        FROM chunks
        WHERE metadata->>'article_id' = %s OR metadata->>'annex_id' = %s
        ORDER BY id
        LIMIT %s;
    """

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, (article_ref, annex_ref, limit))
            return cursor.fetchall()

def search(query: str, limit: int = 10) -> list[dict]:
    pattern = r"article\s+\d+[a-z]?|annex\s+[ivxlcdm]+"

    if re.fullmatch(pattern, query.strip(), re.I):
        return search_exact_reference(query, limit)

    return search_lexical(query, limit)

def search_lexical_relaxed(query: str, limit: int = 10) -> list[dict]:
    sql = """
        WITH q AS (
            SELECT replace(
                plainto_tsquery('english', %s)::text, ' & ', ' | '
            )::tsquery AS terms
        )
        SELECT chunk_id, content, source_url, section_type,
               ts_rank_cd(search_vector, q.terms) AS score
        FROM chunks CROSS JOIN q
        WHERE search_vector @@ q.terms
        ORDER BY score DESC, chunk_id
        LIMIT %s
    """

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, (query, limit))
            return cursor.fetchall()

def search_lexical_idf(query: str, limit: int = 10) -> list[dict]:
    sql = """
        WITH terms AS (
            SELECT unnest(tsvector_to_array(
                to_tsvector('english', %s)
            )) AS word
        ), weights AS (
            SELECT word, ln(
                (SELECT COUNT(*) + 1 FROM chunks)::float / (ndoc + 1)
            ) + 1 AS weight
            FROM ts_stat('SELECT search_vector FROM chunks')
            JOIN terms USING (word)
        )
        SELECT c.chunk_id, c.content, c.source_url, c.section_type,
               SUM(w.weight) AS score
        FROM chunks c
        JOIN weights w ON w.word = ANY(tsvector_to_array(c.search_vector))
        GROUP BY c.id
        ORDER BY score DESC, c.chunk_id
        LIMIT %s
    """

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:
            cursor.execute(sql, (query, limit))
            return cursor.fetchall()