import requests
from fastapi.testclient import TestClient

from rag_engine import api

client = TestClient(api.app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_empty_query():
    response = client.post("/ask", json={"query": ""})
    assert response.status_code == 422


def test_backend_unavailable(monkeypatch):
    def fail(query):
        raise requests.ConnectionError("Simulated failure")

    monkeypatch.setattr(api, "answer_question", fail)

    response = client.post("/ask", json={"query": "Example"})
    assert response.status_code == 503

def test_homepage():
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "ActLens AI" in response.text
    assert 'id="question-form"' in response.text


def test_stylesheet():
    response = client.get("/static/styles.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]
    assert "#question-form" in response.text


def test_javascript():
    response = client.get("/static/app.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert "askActLens" in response.text