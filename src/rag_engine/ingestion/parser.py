from pathlib import Path
from bs4 import BeautifulSoup
from bs4.element import Tag
import re

def load_html(path: Path) -> BeautifulSoup:
    html = path.read_text(encoding="utf-8")
    return BeautifulSoup(html, "html.parser")

def extract_articles(soup: BeautifulSoup) -> list[Tag]:
    headings = soup.find_all("p", class_="title-article-norm")

    articles = []

    for heading in headings:
        articles.append(heading.parent)

    return articles

def extract_article_metadata(article: Tag) -> dict:
    heading = article.find("p", class_="title-article-norm")
    title = article.find("p", class_="stitle-article-norm")

    return {
        "article_id": article.get("id"),
        "article_number": heading.get_text(strip=True),
        "section_title": title.get_text(" ", strip=True),
    }

def extract_chapter_metadata(article: Tag) -> dict:
    for parent in article.parents:
        chapter_id = parent.get("id", "")

        if chapter_id.startswith("cpt_"):
            title = parent.find("p", class_="title-division-2")

            return {
                "chapter_id": chapter_id,
                "chapter_title": title.get_text(" ", strip=True)
            }

    return {}

def extract_metadata(article: Tag) -> dict:
    return {
        **extract_article_metadata(article),
        **extract_chapter_metadata(article)
    }

def extract_paragraphs(article: Tag) -> list[dict]:
    paragraphs = []

    for marker in article.find_all("span", class_="no-parag"):
        container = marker.find_parent("div", class_="grid-container")

        if container is not None and container.parent is article:
            continue

        number = marker.get_text(strip=True)
        content = marker.parent.get_text(" ", strip=True)
        content = content.removeprefix(number).strip()

        blocks = extract_paragraph_blocks(marker)
        reconstructed = " ".join(b["content"] for b in blocks)

        if reconstructed != normalize_whitespace(content):
            blocks = []

        paragraphs.append({
            "paragraph": number.rstrip("."),
            "content": content,
            "blocks": blocks
        })

    return paragraphs

    return paragraphs
def extract_definitions(article: Tag) -> list[dict]:
    definitions = []

    for item in article.find_all("div", class_="grid-container", recursive=False):
        number = item.select_one(".grid-list-column-1")
        content = item.select_one(".grid-list-column-2")

        if number is not None and content is not None:
            definitions.append({
                "definition": number.get_text(strip=True).strip("()"),
                "content": content.get_text(" ", strip=True)
            })

    return definitions

def build_paragraph_chunks(article: Tag) -> list[dict]:
    metadata = extract_metadata(article)
    chunks = []

    for paragraph in extract_paragraphs(article):
        chunk = {
            **metadata,
            **paragraph,
            "chunk_id": f"{metadata['article_id']}_p{paragraph['paragraph']}"
        }

        chunks.append(chunk)

    return chunks

def build_definition_chunks(article: Tag) -> list[dict]:
    metadata = extract_metadata(article)
    chunks = []

    is_definition = metadata["article_id"] == "art_3"
    prefix = "d" if is_definition else "l"
    field = "definition" if is_definition else "list_item"

    for item in extract_definitions(article):
        number = item["definition"]

        chunks.append({
            **metadata,
            field: number,
            "content": item["content"],
            "chunk_id": f"{metadata['article_id']}_{prefix}{number}"
        })

    return chunks

def extract_unnumbered_paragraphs(article: Tag) -> list[dict]:
    paragraphs = []

    for index, item in enumerate(
        article.find_all("p", class_="norm", recursive=False), start=1
    ):
        paragraphs.append({
            "paragraph": None,
            "position": index,
            "content": item.get_text(" ", strip=True)
        })

    return paragraphs

def build_unnumbered_chunks(article: Tag) -> list[dict]:
    metadata = extract_metadata(article)
    chunks = []

    for paragraph in extract_unnumbered_paragraphs(article):
        chunk = {
            **metadata,
            **paragraph,
            "chunk_id": f"{metadata['article_id']}_u{paragraph['position']}"
        }

        chunks.append(chunk)

    return chunks

def build_article_chunks(article: Tag) -> list[dict]:
    return (
        build_paragraph_chunks(article)
        + build_definition_chunks(article)
        + build_unnumbered_chunks(article)
    )

def extract_annexes(soup: BeautifulSoup) -> list[Tag]:
    annexes = {}

    for heading in soup.find_all("p", class_="title-annex-1"):
        container = heading.parent
        annex_id = container.get("id", "")

        if annex_id.startswith("anx_"):
            annexes[annex_id] = container

    return list(annexes.values())

def extract_annex_items(annex: Tag) -> list[dict]:
    items = []
    section = None

    for child in annex.find_all(recursive=False):
        classes = child.get("class", [])

        if "title-gr-seq-level-1" in classes:
            section = child.get_text(" ", strip=True)

        elif "grid-container" in classes:
            number = child.select_one(".grid-list-column-1")
            content = child.select_one(".grid-list-column-2")

            if number is not None and content is not None:
                items.append({
                    "position": len(items) + 1,
                    "section": section,
                    "item_number": number.get_text(strip=True).strip(".()"),
                    "content": content.get_text(" ", strip=True)
                })

    return items

def extract_wrapped_items(annex: Tag) -> list[dict]:
    items = []
    section = None

    for child in annex.find_all(recursive=False):
        if "title-gr-seq-level-1" in child.get("class", []):
            section = child.get_text(" ", strip=True)

        elif child.name == "div" and not child.get("class"):
            text = child.get_text(" ", strip=True)
            match = re.match(r"^(\d+[a-z]?)\.\s+", text)

            if match:
                items.append({
                    "item_number": match.group(1),
                    "section": section,
                    "content": text[match.end():]
                })

    return items

def normalize_whitespace(text: str) -> str:
    return " ".join(text.split())


def extract_annex_codes(annex: Tag) -> list[dict]:
    items = []

    for table in annex.find_all("table"):
        section = table.find_previous("p", class_="title-gr-seq-level-1")
        subsection = table.find_previous("p", class_="title-gr-seq-level-2")

        for row in table.find_all("tr"):
            cells = row.find_all("td", recursive=False)

            if len(cells) != 2:
                continue

            code = normalize_whitespace(cells[0].get_text(" ", strip=True))
            description = normalize_whitespace(cells[1].get_text(" ", strip=True))

            if code == "AIA Code" or not code or not description:
                continue

            items.append({
                "code": code,
                "content": description,
                "section": section.get_text(" ", strip=True) if section else None,
                "subsection": subsection.get_text(" ", strip=True) if subsection else None
            })

    return items

def extract_annex_metadata(annex: Tag) -> dict:
    headings = annex.find_all("p", class_="title-annex-1", recursive=False)
    title = annex.find("p", class_="title-annex-2", recursive=False)

    if title is None and len(headings) > 1:
        title = headings[1]

    return {
        "annex_id": annex.get("id"),
        "annex_number": headings[0].get_text(strip=True),
        "section_title": normalize_whitespace(title.get_text(" ", strip=True)) if title else None,
        "section_type": "annex"
    }

def build_annex_chunks(annex: Tag) -> list[dict]:
    metadata = extract_annex_metadata(annex)
    chunks = []

    groups = [
        ("g", extract_annex_items(annex)),
        ("w", extract_wrapped_items(annex)),
        ("u", extract_annex_prose(annex))
    ]

    if metadata["annex_id"] == "anx_XIV":
        groups.append(("c", extract_annex_codes(annex)))

    for prefix, items in groups:
        for item in items:
            identifier = (
                item.get("position")
                or item.get("item_number")
                or item["code"]
            )

            chunks.append({
                **metadata,
                **item,
                "chunk_id": f"{metadata['annex_id']}_{prefix}{identifier}"
            })

    return chunks

def extract_annex_prose(annex: Tag) -> list[dict]:
    items = []
    section = None
    subsection = None

    for child in annex.find_all(recursive=False):
        classes = child.get("class", [])

        if "title-gr-seq-level-1" in classes:
            section = child.get_text(" ", strip=True)
            subsection = None
        elif "title-gr-seq-level-2" in classes:
            subsection = child.get_text(" ", strip=True)
        elif child.name == "p" and "norm" in classes:
            items.append({
                "position": len(items) + 1,
                "section": section,
                "subsection": subsection,
                "content": normalize_whitespace(child.get_text(" ", strip=True))
            })

    return items

def build_document_chunks(
    soup: BeautifulSoup, document_id: str, source_url: str
) -> list[dict]:
    chunks = []

    groups = [
        (extract_articles(soup), build_article_chunks, "article"),
        (extract_annexes(soup), build_annex_chunks, "annex")
    ]

    for containers, builder, section_type in groups:
        for container in containers:
            for chunk in builder(container):
                chunks.append({
                    **chunk,
                    "document_id": document_id,
                    "section_type": section_type,
                    "source_url": f"{source_url}#{container['id']}",
                    "chunk_id": f"{document_id}:{chunk['chunk_id']}"
                })

    return chunks

def build_recital_chunks(
    soup: BeautifulSoup, document_id: str, source_url: str
) -> list[dict]:
    chunks = []

    for recital in soup.select('[id^="rct_"]'):
        recital_id = recital["id"]
        number = recital_id.removeprefix("rct_")
        text = normalize_whitespace(recital.get_text(" ", strip=True))
        marker = f"({number})"

        if not text.startswith(marker):
            raise ValueError(f"Unexpected recital format: {recital_id}")

        chunks.append({
            "chunk_id": f"{document_id}:{recital_id}",
            "document_id": document_id,
            "section_type": "recital",
            "recital_number": number,
            "content": text.removeprefix(marker).strip(),
            "source_url": f"{source_url}#{recital_id}"
        })

    return chunks

def extract_paragraph_subpoints(marker: Tag) -> list[dict]:
    items = []
    body = marker.parent.find(
        "div", class_="inline-element", recursive=False
    )

    if body is None:
        return items

    for item in body.find_all("div", class_="grid-container", recursive=False):
        label = item.select_one(".grid-list-column-1")
        content = item.select_one(".grid-list-column-2")

        if label is not None and content is not None:
            items.append({
                "subpoint": label.get_text(strip=True).strip("()"),
                "content": normalize_whitespace(content.get_text(" ", strip=True))
            })

    return items

def extract_paragraph_blocks(marker: Tag) -> list[dict]:
    blocks = []
    body = marker.parent.find(
        "div", class_="inline-element", recursive=False
    )

    if body is None:
        return blocks

    for child in body.find_all(recursive=False):
        text = normalize_whitespace(child.get_text(" ", strip=True))
        classes = child.get("class", [])

        if text:
            blocks.append({
                "position": len(blocks) + 1,
                "kind": "amendment" if "modref" in classes else "text",
                "content": text
            })

    return blocks
