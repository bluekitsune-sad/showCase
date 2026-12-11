"use client";

import Link from "next/link";
import {
  useCallback,
  useEffect,
  useRef,
  useState,
  type DragEvent,
  type FormEvent,
} from "react";

import {
  ApiError,
  contentLabel,
  deleteDocument,
  formatBytes,
  formatDate,
  getDocument,
  listDocuments,
  reindexDocument,
  uploadDocument,
  type DocumentDetail,
  type DocumentSummary,
} from "@/lib/api";

const ACCEPTED_EXTENSIONS = [".pdf", ".txt", ".md", ".markdown", ".text"];
const MAX_UPLOAD_BYTES = 15 * 1024 * 1024;
const VISIBLE_CHUNKS = 8;

type ListState = "loading" | "ready" | "error";
type DetailState = "idle" | "loading" | "ready" | "error";
type UploadState = "idle" | "uploading" | "success" | "error";
type Busy = null | "deleting" | "reindexing";

type DetailView = {
  id: string;
  state: "loading" | "ready" | "error";
  document: DocumentDetail | null;
  error: string | null;
};

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Something went wrong. Try again.";
}

function fileExtension(name: string): string {
  const index = name.lastIndexOf(".");
  return index >= 0 ? name.slice(index).toLowerCase() : "";
}

function plural(count: number, word: string): string {
  return count === 1 ? word : `${word}s`;
}

export function Workspace() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [listState, setListState] = useState<ListState>("loading");
  const [listError, setListError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const [detailView, setDetailView] = useState<DetailView | null>(null);
  const [detailNonce, setDetailNonce] = useState(0);

  const [busy, setBusy] = useState<Busy>(null);
  const [mutationError, setMutationError] = useState<string | null>(null);
  const [confirmingDelete, setConfirmingDelete] = useState(false);

  const [file, setFile] = useState<File | null>(null);
  const [uploadState, setUploadState] = useState<UploadState>("idle");
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadNotice, setUploadNotice] = useState<string | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [listNonce, setListNonce] = useState(0);

  useEffect(() => {
    let active = true;

    listDocuments()
      .then((items) => {
        if (!active) {
          return;
        }
        setDocuments(items);
        setListState("ready");
        setSelectedId((current) => {
          if (current && items.some((item) => item.id === current)) {
            return current;
          }
          return items[0]?.id ?? null;
        });
      })
      .catch((error: unknown) => {
        if (!active) {
          return;
        }
        setListState("error");
        setListError(errorMessage(error));
      });

    return () => {
      active = false;
    };
  }, [listNonce]);

  function retryList() {
    setListState("loading");
    setListError(null);
    setListNonce((value) => value + 1);
  }

  useEffect(() => {
    if (!selectedId) {
      return;
    }

    const id = selectedId;
    let active = true;

    getDocument(id)
      .then((next) => {
        if (!active) {
          return;
        }
        setDetailView({ id, state: "ready", document: next, error: null });
      })
      .catch((error: unknown) => {
        if (!active) {
          return;
        }
        setDetailView({ id, state: "error", document: null, error: errorMessage(error) });
      });

    return () => {
      active = false;
    };
  }, [selectedId, detailNonce]);

  const detail =
    selectedId && detailView && detailView.id === selectedId ? detailView.document : null;
  const detailState: DetailState = !selectedId
    ? "idle"
    : detailView && detailView.id === selectedId
      ? detailView.state
      : "loading";
  const detailError = detailState === "error" ? (detailView?.error ?? null) : null;

  function openDocument(id: string) {
    setSelectedId(id);
    setConfirmingDelete(false);
    setMutationError(null);
  }

  function retryDetail() {
    setDetailView(null);
    setDetailNonce((value) => value + 1);
  }

  const chooseFile = useCallback((next: File | null) => {
    setUploadNotice(null);
    if (!next) {
      setFile(null);
      setUploadError(null);
      setUploadState("idle");
      return;
    }

    if (!ACCEPTED_EXTENSIONS.includes(fileExtension(next.name))) {
      setFile(null);
      setUploadState("error");
      setUploadError("Only PDF, TXT and Markdown files are supported.");
      return;
    }

    if (next.size > MAX_UPLOAD_BYTES) {
      setFile(null);
      setUploadState("error");
      setUploadError(
        `That file is ${formatBytes(next.size)}. The limit is ${formatBytes(MAX_UPLOAD_BYTES)}.`,
      );
      return;
    }

    setFile(next);
    setUploadState("idle");
    setUploadError(null);
  }, []);

  function resetFileInput() {
    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }

  async function handleUpload(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file || uploadState === "uploading") {
      return;
    }

    setUploadState("uploading");
    setUploadProgress(0);
    setUploadError(null);
    setUploadNotice(null);

    try {
      const created = await uploadDocument(file, setUploadProgress);
      setUploadState("success");
      setUploadNotice(
        `${created.filename} indexed — ${created.pages} ${plural(created.pages, "page")}, ${created.chunk_count} ${plural(created.chunk_count, "chunk")}.`,
      );
      setFile(null);
      resetFileInput();
      setDocuments((current) => [created, ...current.filter((item) => item.id !== created.id)]);
      openDocument(created.id);
    } catch (error) {
      setUploadState("error");
      setUploadError(errorMessage(error));
    }
  }

  async function handleReindex() {
    if (!detail) {
      return;
    }
    setBusy("reindexing");
    setMutationError(null);
    try {
      const updated = await reindexDocument(detail.id);
      setDetailView({ id: updated.id, state: "ready", document: updated, error: null });
      setDocuments((current) => current.map((item) => (item.id === updated.id ? updated : item)));
    } catch (error) {
      setMutationError(errorMessage(error));
    } finally {
      setBusy(null);
    }
  }

  async function handleDelete() {
    if (!detail) {
      return;
    }
    setBusy("deleting");
    setMutationError(null);
    try {
      await deleteDocument(detail.id);
      const remaining = documents.filter((item) => item.id !== detail.id);
      setDocuments(remaining);
      setConfirmingDelete(false);
      setSelectedId(remaining[0]?.id ?? null);
    } catch (error) {
      setMutationError(errorMessage(error));
    } finally {
      setBusy(null);
    }
  }

  function handleDrop(event: DragEvent<HTMLLabelElement>) {
    event.preventDefault();
    setDragging(false);
    chooseFile(event.dataTransfer.files?.[0] ?? null);
  }

  const visibleChunks = detail ? detail.chunks.slice(0, VISIBLE_CHUNKS) : [];

  return (
    <main className="shell workspace">
      <header className="topbar">
        <Link className="wordmark" href="/">
          DocuMind
        </Link>
        <div className="topbar__right">
          <p className="topbar__note">Local-first document reading</p>
          <Link className="topbar__link" href="/">
            Home
          </Link>
          <Link className="topbar__link" href="/ask">
            Ask
          </Link>
          <Link className="topbar__link" href="/study">
            Study
          </Link>
        </div>
      </header>

      <div className="workspace__head">
        <h1 className="workspace__title">Document workspace</h1>
        <p className="workspace__lede">
          Add a document, check how it was split into pages and passages, and rebuild the index
          when you need to. Everything is stored on this machine.
        </p>
      </div>

      <section className="panel upload" aria-labelledby="upload-title">
        <div className="panel__head">
          <h2 className="panel__title" id="upload-title">
            Add a document
          </h2>
          <span className="muted">PDF, TXT or Markdown · up to 15 MB</span>
        </div>

        <form className="upload__form" onSubmit={handleUpload}>
          <label
            className={`dropzone${dragging ? " is-dragging" : ""}${file ? " has-file" : ""}`}
            onDragOver={(event) => {
              event.preventDefault();
              setDragging(true);
            }}
            onDragLeave={() => setDragging(false)}
            onDrop={handleDrop}
          >
            <input
              ref={fileInputRef}
              className="sr-only"
              type="file"
              accept=".pdf,.txt,.md,.markdown,.text,application/pdf,text/plain,text/markdown"
              onChange={(event) => chooseFile(event.target.files?.[0] ?? null)}
              aria-describedby="upload-hint"
            />
            {file ? (
              <>
                <span className="dropzone__filename">{file.name}</span>
                <span className="dropzone__hint">
                  {formatBytes(file.size)} selected — choose another file to replace it.
                </span>
              </>
            ) : (
              <>
                <span className="dropzone__title">Drop a file here, or browse</span>
                <span className="dropzone__hint">
                  Text is extracted page by page; the original never leaves this machine.
                </span>
              </>
            )}
          </label>

          <div className="upload__actions">
            <button
              className="button"
              type="submit"
              disabled={!file || uploadState === "uploading"}
            >
              {uploadState === "uploading" ? `Indexing… ${uploadProgress}%` : "Upload and index"}
            </button>
            {file && uploadState !== "uploading" && (
              <button
                className="button button--ghost"
                type="button"
                onClick={() => {
                  chooseFile(null);
                  resetFileInput();
                }}
              >
                Clear
              </button>
            )}
          </div>
        </form>

        {uploadState === "uploading" && (
          <div
            className="progress"
            role="progressbar"
            aria-label="Upload progress"
            aria-valuemin={0}
            aria-valuemax={100}
            aria-valuenow={uploadProgress}
          >
            <span style={{ width: `${uploadProgress}%` }} />
          </div>
        )}

        <div aria-live="polite">
          {uploadState === "success" && uploadNotice && (
            <p className="notice notice--success">{uploadNotice}</p>
          )}
          {uploadState === "error" && uploadError && (
            <p className="notice notice--error" role="alert">
              {uploadError}
            </p>
          )}
        </div>
        <p id="upload-hint" className="sr-only">
          Accepted file types are PDF, plain text and Markdown up to 15 megabytes.
        </p>
      </section>

      <div className="workspace__grid">
        <section className="panel doc-list" aria-labelledby="library-title">
          <div className="panel__head">
            <h2 className="panel__title" id="library-title">
              Library
            </h2>
            {listState === "ready" && (
              <span className="count">
                {documents.length} {plural(documents.length, "document")}
              </span>
            )}
          </div>

          {listState === "loading" && (
            <div className="skeleton" aria-hidden="true">
              <span />
              <span />
              <span />
            </div>
          )}

          {listState === "error" && (
            <div className="state state--error" role="alert">
              <p className="state__title">The library could not load</p>
              <p>{listError}</p>
              <button className="button button--ghost" type="button" onClick={retryList}>
                Retry
              </button>
            </div>
          )}

          {listState === "ready" && documents.length === 0 && (
            <div className="state state--empty">
              <p className="state__title">Nothing indexed yet</p>
              <p>Add a PDF or text file above and it will appear here with its pages and chunks.</p>
              <button
                className="button button--ghost"
                type="button"
                onClick={() => fileInputRef.current?.click()}
              >
                Choose a file
              </button>
            </div>
          )}

          {listState === "ready" && documents.length > 0 && (
            <ul className="doc-list__items">
              {documents.map((document) => (
                <li key={document.id}>
                  <button
                    className={`doc-item${selectedId === document.id ? " is-active" : ""}`}
                    type="button"
                    aria-pressed={selectedId === document.id}
                    onClick={() => openDocument(document.id)}
                  >
                    <span className="doc-item__name">{document.filename}</span>
                    <span className="doc-item__meta">
                      {document.pages} {plural(document.pages, "page")} ·{" "}
                      {document.chunk_count} {plural(document.chunk_count, "chunk")}
                    </span>
                    <span className={`status status--${document.status}`}>{document.status}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="panel detail" aria-labelledby="detail-title">
          <div className="panel__head">
            <h2 className="panel__title" id="detail-title">
              Document overview
            </h2>
          </div>

          {detailState === "idle" && (
            <div className="state state--empty">
              <p className="state__title">Select a document</p>
              <p>Pick a file from the library to see its pages, passages and index status.</p>
            </div>
          )}

          {detailState === "loading" && (
            <div className="skeleton" aria-hidden="true">
              <span />
              <span />
              <span />
              <span />
            </div>
          )}

          {detailState === "error" && (
            <div className="state state--error" role="alert">
              <p className="state__title">This document could not load</p>
              <p>{detailError}</p>
              <button className="button button--ghost" type="button" onClick={retryDetail}>
                Retry
              </button>
            </div>
          )}

          {detailState === "ready" && detail && (
            <>
              <div className="detail__head">
                <div>
                  <h3 className="detail__name">{detail.filename}</h3>
                  <p className="detail__meta">
                    {contentLabel(detail.content_type)} · added {formatDate(detail.created_at)}
                  </p>
                </div>
                <span className={`status status--${detail.status}`}>{detail.status}</span>
              </div>

              <dl className="facts">
                <div>
                  <dt>Pages</dt>
                  <dd>{detail.pages}</dd>
                </div>
                <div>
                  <dt>Chunks</dt>
                  <dd>{detail.chunk_count}</dd>
                </div>
                <div>
                  <dt>Characters</dt>
                  <dd>{detail.char_count.toLocaleString()}</dd>
                </div>
                <div>
                  <dt>Size</dt>
                  <dd>{formatBytes(detail.size_bytes)}</dd>
                </div>
              </dl>

              <div className="detail__actions">
                <button
                  className="button"
                  type="button"
                  onClick={() => void handleReindex()}
                  disabled={busy !== null}
                >
                  {busy === "reindexing" ? "Re-indexing…" : "Re-index document"}
                </button>
                <button
                  className="button button--danger"
                  type="button"
                  onClick={() => setConfirmingDelete(true)}
                  disabled={busy !== null || confirmingDelete}
                >
                  Delete
                </button>
              </div>

              {mutationError && (
                <p className="notice notice--error" role="alert">
                  {mutationError}
                </p>
              )}

              {confirmingDelete && (
                <div className="confirm" role="alertdialog" aria-label="Confirm delete">
                  <p>
                    Delete <strong>{detail.filename}</strong> and its {detail.chunk_count}{" "}
                    {plural(detail.chunk_count, "chunk")}? This cannot be undone.
                  </p>
                  <div className="confirm__actions">
                    <button
                      className="button button--danger"
                      type="button"
                      onClick={() => void handleDelete()}
                      disabled={busy !== null}
                    >
                      {busy === "deleting" ? "Deleting…" : "Delete document"}
                    </button>
                    <button
                      className="button button--ghost"
                      type="button"
                      onClick={() => setConfirmingDelete(false)}
                      disabled={busy !== null}
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              )}

              <section className="passages" aria-labelledby="passages-title">
                <div className="passages__head">
                  <h3 className="passages__title" id="passages-title">
                    Indexed passages
                  </h3>
                  <span className="muted">
                    {detail.chunks.length === 0
                      ? "Empty"
                      : `Showing ${visibleChunks.length} of ${detail.chunks.length}`}
                  </span>
                </div>

                {visibleChunks.length === 0 ? (
                  <p className="state">
                    This document has no stored passages. Re-index it to rebuild the index.
                  </p>
                ) : (
                  <ol className="passages__list">
                    {visibleChunks.map((chunk) => (
                      <li className="passage" key={chunk.id}>
                        <div className="passage__meta">
                          <span>
                            Passage {chunk.index + 1} · page {chunk.page}
                          </span>
                          <span>{chunk.char_count.toLocaleString()} chars</span>
                        </div>
                        <p>{chunk.preview}</p>
                      </li>
                    ))}
                  </ol>
                )}
              </section>
            </>
          )}
        </section>
      </div>
    </main>
  );
}
