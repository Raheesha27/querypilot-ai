import sys
from unittest.mock import MagicMock

import pymupdf
from fastapi.testclient import TestClient

sys.modules["app.rag.store"] = MagicMock()
sys.modules["app.agent.graph"] = MagicMock()

from app import main

client = TestClient(main.app)


def upload(name, data):
    return client.post("/documents", files={"file": (name, data)})


def make_pdf(text):
    doc = pymupdf.open()
    doc.new_page().insert_text((72, 72), text)
    return doc.tobytes()


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_rejects_non_pdf():
    assert upload("notes.txt", b"hello").status_code == 400


def test_rejects_broken_pdf():
    assert upload("bad.pdf", b"not a pdf").status_code == 400


def test_uploads_pdf(monkeypatch):
    monkeypatch.setattr(main, "add_document", lambda name, pages: 1)
    response = upload("ok.pdf", make_pdf("Hello"))
    assert response.status_code == 200
    assert response.json()["page_count"] == 1


def test_chat_failure_returns_503(monkeypatch):
    monkeypatch.setattr(main, "run_agent", MagicMock(side_effect=RuntimeError))
    assert client.post("/chat?question=hi").status_code == 503


def test_unknown_report_returns_404(monkeypatch):
    monkeypatch.setattr(main, "review_report", lambda approval_id, approve: None)
    response = client.post("/reports/abc/review?approve=true")
    assert response.status_code == 404