from bs4 import BeautifulSoup

from rag_engine.ingestion.parser import (
    extract_articles, extract_paragraphs
)


def test_article_paragraph_extraction():
    html = """
    <div id="art_1">
        <p class="title-article-norm">Article 1</p>
        <div class="norm">
            <span class="no-parag">1.</span>
            <div class="norm inline-element">Example requirement.</div>
        </div>
    </div>
    """

    soup = BeautifulSoup(html, "html.parser")
    articles = extract_articles(soup)
    paragraphs = extract_paragraphs(articles[0])

    assert len(articles) == 1
    assert articles[0]["id"] == "art_1"
    assert paragraphs[0]["paragraph"] == "1"
    assert paragraphs[0]["content"] == "Example requirement."