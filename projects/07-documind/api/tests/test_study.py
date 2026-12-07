"""Study-tool generation, persistence and export tests."""

import pytest

from app.config import get_settings
from app.db import init_db
from app.services import study
from app.services.documents import delete_document, ingest_document

SAMPLE = (
    b"The Aster lamp is covered for two years against manufacturing defects. "
    b"The warranty does not cover water ingress or accidental damage. "
    b"Replacement parts ship within five business days of an approved claim. "
    b"Customers must register the serial number before opening a claim."
)


@pytest.fixture()
def empty_index(tmp_path, monkeypatch):
    monkeypatch.setenv("DOCUMIND_DATABASE_PATH", str(tmp_path / "documind-test.db"))
    monkeypatch.setenv("DOCUMIND_SEED_DEMO", "false")
    get_settings.cache_clear()
    init_db()
    yield
    get_settings.cache_clear()


def test_generate_study_set_is_deterministic_and_persisted(empty_index) -> None:
    document_id = ingest_document("aster.txt", "text/plain", SAMPLE)

    first = study.generate_study_set(document_id)
    second = study.get_study_set(document_id)

    assert first["document_name"] == "aster.txt"
    assert first["summary"]
    assert first["key_points"]
    assert first["flashcards"]
    assert first["notes"].startswith("# Notes")
    assert second["summary"] == first["summary"]
    assert second["flashcards"] == first["flashcards"]

    regenerated = study.generate_study_set(document_id)
    assert regenerated["created_at"] == first["created_at"]
    assert regenerated["flashcards"] == first["flashcards"]


def test_export_markdown_contains_notes_and_cards(empty_index) -> None:
    document_id = ingest_document("aster.txt", "text/plain", SAMPLE)

    filename, markdown = study.export_markdown(document_id)

    assert filename == "aster.txt-study.md"
    assert "## Summary" in markdown
    assert "## Flashcards" in markdown
    assert "**Q:**" in markdown
    assert "## Notes and outline" in markdown
    assert "### Outline" in markdown
    assert "#### Page 1" in markdown


def test_missing_study_set_raises(empty_index) -> None:
    document_id = ingest_document("aster.txt", "text/plain", SAMPLE)

    with pytest.raises(study.StudyNotFound):
        study.get_study_set(document_id)

    with pytest.raises(study.StudyNotFound):
        study.generate_study_set("does-not-exist")


def test_deleting_document_removes_study_set(empty_index) -> None:
    document_id = ingest_document("aster.txt", "text/plain", SAMPLE)
    study.generate_study_set(document_id)

    delete_document(document_id)

    with pytest.raises(study.StudyNotFound):
        study.get_study_set(document_id)
