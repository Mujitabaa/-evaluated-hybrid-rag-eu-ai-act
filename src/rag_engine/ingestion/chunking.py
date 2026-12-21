import json
from pathlib import Path
from tokenizers import Tokenizer
from huggingface_hub import hf_hub_download
import re

MODEL_ID = "sentence-transformers/all-MiniLM-L6-v2"


def load_tokenizer(model_id: str = MODEL_ID):
    path = hf_hub_download(model_id, "tokenizer.json")
    config = json.loads(Path(path).read_text())

    config["truncation"] = None
    config["padding"] = None

    tokenizer = Tokenizer.from_str(json.dumps(config))

    if hasattr(tokenizer, "compile"):
        tokenizer = tokenizer.compile()

    path = hf_hub_download(model_id, "sentence_bert_config.json")
    model_config = json.loads(Path(path).read_text())

    return tokenizer, model_config["max_seq_length"]

def pack_units(units: list[str], tokenizer, limit: int) -> list[str]:
    chunks = []
    current = ""

    for unit in units:
        if len(tokenizer.encode(unit).ids) > limit:
            raise ValueError("Individual unit exceeds token limit")

        candidate = f"{current} {unit}".strip()

        if len(tokenizer.encode(candidate).ids) <= limit:
            current = candidate
        else:
            chunks.append(current)
            current = unit

    if current:
        chunks.append(current)

    return chunks

def split_text(text: str, tokenizer, limit: int) -> list[str]:
    text = " ".join(text.split())
    sentences = re.split(r"(?<=[.!?;])\s+", text)

    units = []

    for sentence in sentences:
        if len(tokenizer.encode(sentence).ids) > limit:
            units.extend(pack_units(sentence.split(), tokenizer, limit))
        else:
            units.append(sentence)

    return pack_units(units, tokenizer, limit)

def split_chunk_content(chunk: dict, tokenizer, limit: int) -> list[str]:
    content = " ".join(chunk["content"].split())

    if len(tokenizer.encode(content).ids) <= limit:
        return [content]

    blocks = chunk.get("blocks", [])

    if not blocks:
        return split_text(content, tokenizer, limit)

    units = []

    for block in blocks:
        text = block["content"]

        if len(tokenizer.encode(text).ids) > limit:
            units.extend(split_text(text, tokenizer, limit))
        else:
            units.append(text)

    return pack_units(units, tokenizer, limit)

def prepare_chunk(chunk: dict, tokenizer, limit: int) -> list[dict]:
    parts = split_chunk_content(chunk, tokenizer, limit)
    parent_id = chunk["chunk_id"]
    metadata = {k: v for k, v in chunk.items() if k != "blocks"}

    if " ".join(parts) != " ".join(chunk["content"].split()):
        raise ValueError(f"Content loss detected: {parent_id}")

    return [
        {
            **metadata,
            "chunk_id": parent_id if len(parts) == 1 else f"{parent_id}:part_{i}",
            "parent_chunk_id": parent_id,
            "part": i,
            "part_count": len(parts),
            "content": part,
            "token_count": len(tokenizer.encode(part).ids)
        }
        for i, part in enumerate(parts, start=1)
    ]

def prepare_corpus(chunks: list[dict], tokenizer, limit: int) -> list[dict]:
    prepared = []

    for chunk in chunks:
        prepared.extend(prepare_chunk(chunk, tokenizer, limit))

    if len({c["chunk_id"] for c in prepared}) != len(prepared):
        raise ValueError("Duplicate chunk IDs detected")

    if any(c["token_count"] > limit for c in prepared):
        raise ValueError("Oversized chunk detected")

    if any(not c["content"].strip() for c in prepared):
        raise ValueError("Empty chunk detected")

    return prepared
