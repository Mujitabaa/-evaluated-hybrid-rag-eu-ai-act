CREATE TABLE IF NOT EXISTS chunks (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    chunk_id TEXT UNIQUE NOT NULL,
    document_id TEXT NOT NULL,
    section_type TEXT NOT NULL,
    chapter TEXT,
    article TEXT,
    paragraph TEXT,
    content TEXT NOT NULL,
    source_url TEXT NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}',
    embedding VECTOR(384),
    search_vector TSVECTOR GENERATED ALWAYS AS (
        to_tsvector('english', content)
    ) STORED
);

-- Lexical search index
CREATE INDEX IF NOT EXISTS idx_chunks_search
ON chunks USING GIN (search_vector);

-- Semantic search index
CREATE INDEX IF NOT EXISTS idx_chunks_embedding
ON chunks USING HNSW (embedding vector_cosine_ops);
