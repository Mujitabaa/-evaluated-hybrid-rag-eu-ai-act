import os
import requests

from rag_engine.generation.schemas import GroundedDraft

def build_generation_schema(allowed_ids: list[str]) -> dict:
    schema = GroundedDraft.model_json_schema()

    schema["properties"]["citation_ids"]["items"]["enum"] = allowed_ids

    return schema

def generate_draft(
    prompt: str,
    allowed_ids: list[str] | None = None
) -> GroundedDraft:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")

    schema = build_generation_schema(allowed_ids) if allowed_ids is not None else GroundedDraft.model_json_schema()

    response = requests.post(
        f"{base_url.rstrip('/')}/api/generate",
        json={
            "model": model,
            "prompt": prompt,
            "format": schema,
            "stream": False,
            "keep_alive": 0,
            "options": {"temperature": 0, "num_ctx": 4096}
        },
        timeout=120
    )

    response.raise_for_status()
    return GroundedDraft.model_validate_json(response.json()["response"])