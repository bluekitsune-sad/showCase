"""Retrieval, citation and conversation-history tests for the Q&A service."""

import pytest

from app.config import get_settings
from app.db import init_db
from app.services import qa
from app.services.documents import ingest_document


@pytest.fixture()
def empty_index(tmp_path, monkeypatch):
    monkeypatch.setenv("DOCUMIND_DATABASE_PATH", str(tmp_path / "documind-test.db"))
    monkeypatch.setenv("DOCUMIND_SEED_DEMO", "false")
    monkeypatch.setenv("DOCUMIND_LLM_PROVIDER", "mock")
    get_settings.cache_clear()
    init_db()
    yield
    get_settings.cache_clear()


def test_question_without_documents_refuses_to_guess(empty_index) -> None:
    result = qa.ask("What does the warranty cover?", [], None)
    answer = result["messages"][-1]

    assert answer["role"] == "assistant"
    assert answer["citations"] == []
    assert "could not find a passage" in answer["content"]


def test_answer_cites_passage_and_keeps_history(empty_index) -> None:
    document_id = ingest_document(
        "aster.txt",
        "text/plain",
        b"The Aster lamp is covered for two years against manufacturing defects. "
        b"The warranty does not cover water ingress or accidental damage.",
    )

    first = qa.ask("How long is the lamp warranty?", [document_id], None)
    answer = first["messages"][-1]

    assert answer["role"] == "assistant"
    assert "[1]" in answer["content"]
    assert answer["citations"][0]["document_id"] == document_id
    assert answer["citations"][0]["page"] == 1
    assert "two years" in answer["citations"][0]["quote"].lower()

    second = qa.ask("What is not covered?", [document_id], first["id"])

    assert second["id"] == first["id"]
    assert len(second["messages"]) == 4
    assert [message["role"] for message in second["messages"]] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]
