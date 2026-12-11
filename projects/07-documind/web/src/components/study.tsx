"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import {
  ApiError,
  formatDate,
  generateStudySet,
  getStudySet,
  listDocuments,
  studyExportUrl,
  type DocumentSummary,
  type StudySet,
} from "@/lib/api";

type LoadState = "loading" | "ready" | "error";
type StudyState = "idle" | "loading" | "ready" | "missing" | "error";

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Something went wrong. Try again.";
}

export function Study() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [documentState, setDocumentState] = useState<LoadState>("loading");
  const [documentError, setDocumentError] = useState<string | null>(null);

  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [study, setStudy] = useState<StudySet | null>(null);
  const [studyState, setStudyState] = useState<StudyState>("idle");
  const [studyError, setStudyError] = useState<string | null>(null);
  const [generating, setGenerating] = useState(false);
  const [revealed, setRevealed] = useState<Set<string>>(new Set());

  useEffect(() => {
    let active = true;
    listDocuments()
      .then((items) => {
        if (!active) {
          return;
        }
        setDocuments(items);
        setDocumentState("ready");
        if (items.length > 0) {
          setSelectedId(items[0].id);
          setStudyState("loading");
        }
      })
      .catch((error: unknown) => {
        if (!active) {
          return;
        }
        setDocumentState("error");
        setDocumentError(errorMessage(error));
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    if (!selectedId) {
      return;
    }

    let active = true;

    getStudySet(selectedId)
      .then((result) => {
        if (!active) {
          return;
        }
        setStudy(result);
        setStudyState("ready");
      })
      .catch((error: unknown) => {
        if (!active) {
          return;
        }
        setStudy(null);
        if (error instanceof ApiError && error.status === 404) {
          setStudyState("missing");
          return;
        }
        setStudyState("error");
        setStudyError(errorMessage(error));
      });

    return () => {
      active = false;
    };
  }, [selectedId]);

  async function generate() {
    if (!selectedId || generating) {
      return;
    }
    setGenerating(true);
    setStudyError(null);
    try {
      const result = await generateStudySet(selectedId);
      setStudy(result);
      setStudyState("ready");
      setRevealed(new Set());
    } catch (error) {
      setStudyState("error");
      setStudyError(errorMessage(error));
    } finally {
      setGenerating(false);
    }
  }

  function selectDocument(documentId: string) {
    if (documentId === selectedId) {
      return;
    }
    setSelectedId(documentId);
    setStudy(null);
    setStudyState("loading");
    setStudyError(null);
    setRevealed(new Set());
  }

  function toggleCard(cardId: string) {
    setRevealed((current) => {
      const next = new Set(current);
      if (next.has(cardId)) {
        next.delete(cardId);
      } else {
        next.add(cardId);
      }
      return next;
    });
  }

  const selected = documents.find((document) => document.id === selectedId) ?? null;

  return (
    <main className="shell study">
      <header className="topbar">
        <Link className="wordmark" href="/">
          DocuMind
        </Link>
        <div className="topbar__right">
          <p className="topbar__note">Notes and recall from the source</p>
          <Link className="topbar__link" href="/ask">
            Ask
          </Link>
          <Link className="topbar__link" href="/workspace">
            Workspace
          </Link>
          <Link className="topbar__link" href="/study" aria-current="page">
            Study
          </Link>
        </div>
      </header>

      <div className="workspace__head">
        <h1 className="workspace__title">Study tools</h1>
        <p className="workspace__lede">
          Turn an indexed document into a summary, key points, notes and flashcards. Everything is
          extracted from the document itself, so you can check it against the source and export it
          as Markdown.
        </p>
      </div>

      <div className="study__grid">
        <aside className="panel study__docs" aria-labelledby="study-docs-title">
          <div className="panel__head">
            <h2 className="panel__title" id="study-docs-title">
              Documents
            </h2>
            {documents.length > 0 ? <span className="count">{documents.length}</span> : null}
          </div>

          {documentState === "loading" ? (
            <div className="skeleton" aria-hidden="true">
              <span />
              <span />
              <span />
            </div>
          ) : null}

          {documentState === "error" ? (
            <div className="state state--error" role="alert">
              <p className="state__title">Documents could not load</p>
              <p>{documentError}</p>
            </div>
          ) : null}

          {documentState === "ready" && documents.length === 0 ? (
            <div className="state state--empty">
              <p className="state__title">Nothing to study yet</p>
              <p>
                <Link href="/workspace">Upload a document in the workspace</Link> and it will
                appear here.
              </p>
            </div>
          ) : null}

          {documentState === "ready" && documents.length > 0 ? (
            <ul className="doc-list__items">
              {documents.map((document) => (
                <li key={document.id}>
                  <button
                    type="button"
                    className={`doc-item ${document.id === selectedId ? "is-active" : ""}`}
                    onClick={() => selectDocument(document.id)}
                    aria-pressed={document.id === selectedId}
                  >
                    <span className="doc-item__name">{document.filename}</span>
                    <span className="doc-item__meta">
                      {document.pages} {document.pages === 1 ? "page" : "pages"} ·{" "}
                      {document.chunk_count} chunks
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          ) : null}
        </aside>

        <section className="panel study__panel" aria-labelledby="study-panel-title">
          <div className="panel__head">
            <h2 className="panel__title" id="study-panel-title">
              {selected ? selected.filename : "Study set"}
            </h2>
            {studyState === "ready" && study ? (
              <span className="muted">Updated {formatDate(study.updated_at)}</span>
            ) : null}
          </div>

          {!selected && documentState === "ready" ? (
            <div className="state state--empty">
              <p className="state__title">Choose a document</p>
              <p>Pick a document on the left to see its summary, notes and flashcards.</p>
            </div>
          ) : null}

          {studyState === "loading" ? (
            <div className="skeleton" aria-hidden="true">
              <span />
              <span />
              <span />
              <span />
            </div>
          ) : null}

          {studyState === "missing" ? (
            <div className="state state--empty">
              <p className="state__title">No study set yet</p>
              <p>
                Generate a summary, key points, notes and flashcards from{" "}
                <strong>{selected?.filename ?? "this document"}</strong>.
              </p>
              <button type="button" className="button" onClick={generate} disabled={generating}>
                {generating ? "Generating…" : "Generate study set"}
              </button>
              {studyError ? (
                <p className="notice notice--error" role="alert">
                  {studyError}
                </p>
              ) : null}
            </div>
          ) : null}

          {studyState === "error" ? (
            <div className="state state--error" role="alert">
              <p className="state__title">Study set could not load</p>
              <p>{studyError}</p>
              <button
                type="button"
                className="button button--ghost"
                onClick={() => {
                  if (selectedId) {
                    setStudyState("loading");
                    setStudyError(null);
                    getStudySet(selectedId)
                      .then((result) => {
                        setStudy(result);
                        setStudyState("ready");
                      })
                      .catch((error: unknown) => {
                        setStudyState("error");
                        setStudyError(errorMessage(error));
                      });
                  }
                }}
              >
                Try again
              </button>
            </div>
          ) : null}

          {studyState === "ready" && study ? (
            <div className="study__content">
              <div className="study__actions">
                <button
                  type="button"
                  className="button button--ghost"
                  onClick={generate}
                  disabled={generating}
                >
                  {generating ? "Regenerating…" : "Regenerate"}
                </button>
                <a
                  className="button button--ghost"
                  href={studyExportUrl(study.document_id)}
                  download
                >
                  Export Markdown
                </a>
              </div>

              <section className="study__section" aria-labelledby="study-summary-title">
                <h3 className="study__heading" id="study-summary-title">
                  Summary
                </h3>
                <p className="study__summary">{study.summary}</p>
              </section>

              <section className="study__section" aria-labelledby="study-points-title">
                <h3 className="study__heading" id="study-points-title">
                  Key information
                </h3>
                {study.key_points.length > 0 ? (
                  <ul className="study__points">
                    {study.key_points.map((point) => (
                      <li key={point}>{point}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="muted">No key points were extracted from this document.</p>
                )}
              </section>

              <section className="study__section" aria-labelledby="study-notes-title">
                <h3 className="study__heading" id="study-notes-title">
                  Notes
                </h3>
                <pre className="study__notes">{study.notes}</pre>
              </section>

              <section className="study__section" aria-labelledby="study-cards-title">
                <div className="passages__head">
                  <h3 className="study__heading" id="study-cards-title">
                    Flashcards
                  </h3>
                  <span className="count">{study.flashcards.length}</span>
                </div>
                {study.flashcards.length > 0 ? (
                  <ul className="flashcards">
                    {study.flashcards.map((card, index) => {
                      const open = revealed.has(card.id);
                      return (
                        <li key={card.id} className="flashcard">
                          <p className="flashcard__meta">
                            Card {index + 1} · page {card.page}
                          </p>
                          <p className="flashcard__question">{card.question}</p>
                          <button
                            type="button"
                            className="button button--ghost"
                            onClick={() => toggleCard(card.id)}
                            aria-expanded={open}
                          >
                            {open ? "Hide answer" : "Show answer"}
                          </button>
                          {open ? <p className="flashcard__answer">{card.answer}</p> : null}
                        </li>
                      );
                    })}
                  </ul>
                ) : (
                  <p className="muted">No flashcards were generated from this document.</p>
                )}
              </section>
            </div>
          ) : null}
        </section>
      </div>
    </main>
  );
}
