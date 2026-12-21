from pathlib import Path
from bs4 import BeautifulSoup

path = Path("data/raw/eu_ai_act_2026-07-27.html")

html = path.read_text(encoding="utf-8")
soup = BeautifulSoup(html, "html.parser")

print(soup.title.get_text())

from collections import Counter

tags = Counter(tag.name for tag in soup.find_all())

for name, count in tags.most_common(10):
    print(name, count)

paragraph_classes = Counter(
    tuple(p.get("class", []))
    for p in soup.find_all("p")
)

for name, count in paragraph_classes.most_common(15):
    print(name, count)

articles = soup.find_all("p", class_="title-article-norm")

print("Article headings found:", len(articles))

for article in articles[:5]:
    print(article.get_text(strip=True))

titles = soup.find_all("p", class_="stitle-article-norm")

for title in titles[:5]:
    print(title.get_text(strip=True))

first_article = articles[0]

print(first_article.parent.name)
print(first_article.parent.attrs)
print(first_article.parent.prettify()[:1500])

for article in articles[:10]:
    container = article.parent
    print(
        container.get("id"),
        article.get_text(strip=True)
    )

for paragraph in first_article.parent.find_all("span", class_="no-parag"):
    print(paragraph.get_text(strip=True))

for marker in first_article.parent.find_all("span", class_="no-parag"):
    paragraph = marker.parent

    number = marker.get_text(strip=True)
    content = paragraph.get_text(separator=" ", strip=True)
    content = content.removeprefix(number).strip()

    print(number, content[:200])

for article in articles[:10]:
    container = article.parent
    markers = container.find_all("span", class_="no-parag")

    print(container.get("id"), len(markers))

article_three = soup.find("div", id="art_3")

print(article_three.prettify()[:2500])

definitions = article_three.find_all(
    "div", class_="grid-container", recursive=False
)

for definition in definitions[:5]:
    number = definition.select_one(".grid-list-column-1")
    content = definition.select_one(".grid-list-column-2")

    print(number.get_text(strip=True))
    print(content.get_text(" ", strip=True)[:150])

for parent in first_article.parent.parents:
    print(
        parent.name,
        parent.get("id"),
        parent.get("class")
    )

chapter = soup.find("div", id="cpt_I")

headings = chapter.find_all("p", class_="title-division-1")

for heading in headings[:5]:
    print(heading.get_text(" ", strip=True))

chapter_title = chapter.find("p", class_="title-division-2")

print(chapter_title.get_text(" ", strip=True))
