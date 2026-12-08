"""Retrieval quality checks against a small, deterministic evaluation set.

The fixture holds synthetic documents and questions. Each question must rank the
document that actually answers it first, quoting the expected phrase, so a change
to chunking or embeddings that breaks retrieval fails here instead of in the UI.
"""

import json
from pathlib import Path

import pytest

from app.config import get_settings
from app.db import init_db
from app.services import qa
from app.services.documents import ingest_document

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "retrieval_eval.json"
SPEC = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
CASES = SPEC["cases"]


@pytest.fixture()
def eval_index(tmp_path, monkeypatch):
    monkeypatch.setenv("DOCUMIND_DATABASE_PATH", str(tmp_path / "retrieval-eval.db"))
    monkeypatch.setenv("DOCUMIND_SEED_DEMO", "false")
    monkeypatch.setenv("DOCUMIND_LLM_PROVIDER", "mock")
    get_settings.cache_clear()
    init_db()

    document_ids: dict[str, str] = {}
    for document in SPEC["documents"]:
        document_ids[document["filename"]] = ingest_document(
            document["filename"],
            document["content_type"],
            document["text"].encode("utf-8"),
        )

    yield document_ids
    get_settings.cache_clear()


@pytest.mark.parametrize("case", CASES, ids=[case["question"] for case in CASES])
def test_expected_document_is_retrieved(case, eval_index) -> None:
    results = qa.retrieve(case["question"], top_k=3, min_score=0.0)

    assert results, f"No passage retrieved for {case['question']!r}"
    expected_id = eval_index[case["expected_document"]]
    matches = [passage for passage in results if passage.document_id == expected_id]
    assert matches, (
        f"{case['question']!r} returned "
        f"{[passage.document_name for passage in results]}, expected {case['expected_document']!r}"
    )
    assert any(case["expected_substring"].lower() in passage.text.lower() for passage in matches)


def test_retrieval_respects_document_scope(eval_index) -> None:
    scoped_id = eval_index["consulting-agreement.txt"]

    results = qa.retrieve("lamp warranty", document_ids=[scoped_id], top_k=3, min_score=0.0)

    assert results
    assert all(passage.document_id == scoped_id for passage in results)
