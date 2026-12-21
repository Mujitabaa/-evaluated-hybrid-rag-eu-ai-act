from pathlib import Path
from .parser import load_html, build_document_chunks, build_recital_chunks

BASE_URL = "https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:"


def build_corpus(raw_dir: Path) -> list[dict]:
    consolidated = load_html(raw_dir / "eu_ai_act_2026-07-27.html")
    original = load_html(raw_dir / "eu_ai_act_2024_original.html")

    chunks = build_document_chunks(
        consolidated, "02024R1689-20260727",
        BASE_URL + "02024R1689-20260727"
    )

    chunks.extend(build_recital_chunks(
        original, "32024R1689",
        BASE_URL + "32024R1689"
    ))

    return chunks