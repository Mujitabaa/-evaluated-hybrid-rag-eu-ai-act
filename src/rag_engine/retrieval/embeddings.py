from functools import lru_cache

from sentence_transformers import SentenceTransformer

MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    return SentenceTransformer(MODEL_ID, device="cpu")

def embed_texts(texts: list[str]) -> list[list[float]]:
    model = get_model()

    embeddings = model.encode(
        texts,
        batch_size=16,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return embeddings.tolist()

def format_embedding_text(chunk: dict) -> str:
    fields = [
        chunk.get("article_number"),
        chunk.get("annex_number"),
        chunk.get("section_title")
    ]

    header = " | ".join(field for field in fields if field)

    return f"{header}\n{chunk['content']}" if header else chunk["content"]