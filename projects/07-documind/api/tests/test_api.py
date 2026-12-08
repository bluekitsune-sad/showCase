"""End-to-end API tests that exercise the HTTP surface with a temporary database."""

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import create_app

TXT = b"The Aster lamp is covered for two years against manufacturing defects."


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DOCUMIND_DATABASE_PATH", str(tmp_path / "documind-api.db"))
    monkeypatch.setenv("DOCUMIND_SEED_DEMO", "false")
    monkeypatch.setenv("DOCUMIND_LLM_PROVIDER", "mock")
    get_settings.cache_clear()
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


def _upload(client: TestClient, name: str = "aster.txt", data: bytes = TXT) -> dict:
    response = client.post(
        "/documents",
        files={"file": (name, data, "text/plain")},
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_health_reports_mock_mode(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["mock_mode"] is True


def test_empty_library_starts_clean(client: TestClient) -> None:
    response = client.get("/documents")

    assert response.status_code == 200
    assert response.json() == []


def test_upload_list_detail_and_delete(client: TestClient) -> None:
    document = _upload(client)

    assert document["filename"] == "aster.txt"
    assert document["status"] == "indexed"
    assert document["chunk_count"] >= 1
    assert document["chunks"]

    listing = client.get("/documents").json()
    assert [item["id"] for item in listing] == [document["id"]]

    detail = client.get(f"/documents/{document['id']}")
    assert detail.status_code == 200
    assert detail.json()["filename"] == "aster.txt"

    assert client.delete(f"/documents/{document['id']}").status_code == 204
    assert client.get(f"/documents/{document['id']}").status_code == 404


def test_unsupported_and_blank_uploads_are_rejected(client: TestClient) -> None:
    unsupported = client.post(
        "/documents",
        files={"file": ("photo.png", b"\x89PNG\r\n", "image/png")},
    )
    blank = client.post(
        "/documents",
        files={"file": ("blank.txt", b"   \n\t  ", "text/plain")},
    )

    assert unsupported.status_code == 415
    assert blank.status_code == 422


def test_oversize_upload_is_rejected(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("DOCUMIND_MAX_UPLOAD_BYTES", "16")
    get_settings.cache_clear()

    response = client.post(
        "/documents",
        files={"file": ("big.txt", b"x" * 64, "text/plain")},
    )

    assert response.status_code == 413


def test_reindex_and_missing_document(client: TestClient) -> None:
    document = _upload(client)

    reindexed = client.post(f"/documents/{document['id']}/reindex")
    assert reindexed.status_code == 200
    assert reindexed.json()["status"] == "indexed"

    assert client.post("/documents/does-not-exist/reindex").status_code == 404


def test_question_without_sources_does_not_cite(client: TestClient) -> None:
    response = client.post(
        "/conversations",
        json={"question": "What does the warranty cover?", "document_ids": []},
    )

    assert response.status_code == 201
    answer = response.json()["messages"][-1]
    assert answer["role"] == "assistant"
    assert answer["citations"] == []
    assert "could not find a passage" in answer["content"]


def test_empty_question_is_rejected(client: TestClient) -> None:
    response = client.post("/conversations", json={"question": "", "document_ids": []})

    assert response.status_code == 422


def test_cited_answer_conversation_lifecycle(client: TestClient) -> None:
    document = _upload(client)

    first = client.post(
        "/conversations",
        json={"question": "How long is the lamp warranty?", "document_ids": [document["id"]]},
    )
    assert first.status_code == 201
    conversation = first.json()
    answer = conversation["messages"][-1]
    assert "[1]" in answer["content"]
    assert answer["citations"][0]["document_id"] == document["id"]

    detail = client.get(f"/conversations/{conversation['id']}")
    assert detail.status_code == 200
    assert len(detail.json()["messages"]) == 2

    listing = client.get("/conversations").json()
    assert [item["id"] for item in listing] == [conversation["id"]]

    assert client.delete(f"/conversations/{conversation['id']}").status_code == 204
    assert client.get(f"/conversations/{conversation['id']}").status_code == 404


def test_conversation_follow_up_keeps_scope(client: TestClient) -> None:
    document = _upload(client)
    first = client.post(
        "/conversations",
        json={"question": "How long is the lamp warranty?", "document_ids": [document["id"]]},
    ).json()

    second = client.post(
        "/conversations",
        json={
            "question": "What is not covered?",
            "document_ids": [],
            "conversation_id": first["id"],
        },
    )

    assert second.status_code == 201
    assert second.json()["id"] == first["id"]
    assert len(second.json()["messages"]) == 4


def test_missing_conversation_is_404(client: TestClient) -> None:
    assert client.get("/conversations/does-not-exist").status_code == 404
    assert client.delete("/conversations/does-not-exist").status_code == 404


def test_study_endpoints_and_markdown_export(client: TestClient) -> None:
    document = _upload(client)

    assert client.get(f"/documents/{document['id']}/study").status_code == 404

    generated = client.post(f"/documents/{document['id']}/study")
    assert generated.status_code == 200
    study_set = generated.json()
    assert study_set["document_name"] == "aster.txt"
    assert study_set["summary"]
    assert study_set["flashcards"]

    assert client.get(f"/documents/{document['id']}/study").status_code == 200

    export = client.get(f"/documents/{document['id']}/study/export")
    assert export.status_code == 200
    assert export.headers["content-type"].startswith("text/markdown")
    assert "attachment" in export.headers["content-disposition"]
    assert "## Summary" in export.text
    assert "## Flashcards" in export.text

    assert client.post("/documents/does-not-exist/study").status_code == 404
