"use client";

import Link from "next/link";
import {
  useEffect,
  useRef,
  useState,
  type FormEvent,
  type MouseEvent,
} from "react";

import {
  ApiError,
  askQuestion,
  deleteConversation,
  formatDate,
  getConversation,
  listConversations,
  listDocuments,
  type Citation,
  type ConversationDetail,
  type ConversationSummary,
  type DocumentSummary,
  type Message,
} from "@/lib/api";

type LoadState = "loading" | "ready" | "error";
type ConversationState = "idle" | "loading" | "ready" | "error";

const SAMPLE_QUESTIONS = [
  "What did the study find about recall?",
  "How long do invoices take to pay?",
  "How do I replace the lamp adapter?",
];

function errorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Something went wrong. Try again.";
}

function summaryOf(conversation: ConversationDetail): ConversationSummary {
  return {
    id: conversation.id,
    title: conversation.title,
    document_ids: conversation.document_ids,
    message_count: conversation.messages.length,
    created_at: conversation.created_at,
    updated_at: conversation.updated_at,
  };
}

function scopeLabel(scope: string[], documents: DocumentSummary[]): string {
  if (scope.length === 0) {
    return "All indexed documents";
  }
  if (scope.length === 1) {
    return documents.find((document) => document.id === scope[0])?.filename ?? "1 selected document";
  }
  return `${scope.length} selected documents`;
}

function Answer({ message, onCite }: { message: Message; onCite: (citation: Citation) => void }) {
  const byIndex = new Map(message.citations.map((citation) => [citation.index, citation]));
  const parts = message.content.split(/(\[\d+\])/g);

  return (
    <div className="bubble__text">
      {parts.map((part, partIndex) => {
        const marker = part.match(/^\[(\d+)\]$/);
        if (!marker) {
          return <span key={`${message.id}-${partIndex}`}>{part}</span>;
        }
        const citation = byIndex.get(Number(marker[1]));
        if (!citation) {
          return <span key={`${message.id}-${partIndex}`}>{part}</span>;
        }
        return (
          <button
            key={`${message.id}-${partIndex}`}
            type="button"
            className="cite"
            aria-label={`Open source ${citation.index}: ${citation.document_name}, page ${citation.page}`}
            onClick={() => onCite(citation)}
          >
            {citation.index}
          </button>
        );
      })}
    </div>
  );
}

function SourcePanel({
  citation,
  onClear,
}: {
  citation: Citation | null;
  onClear: () => void;
}) {
  return (
    <aside className="panel ask__source" aria-labelledby="source-title">
      <div className="panel__head">
        <h2 className="panel__title" id="source-title">
          Source passage
        </h2>
        {citation ? (
          <button type="button" className="button button--ghost" onClick={onClear}>
            Clear
          </button>
        ) : null}
      </div>
      {citation ? (
        <figure className="source-detail">
          <figcaption>
            <strong>{citation.document_name}</strong>
            <span>
              Page {citation.page} · match {Math.max(0, Math.round(citation.score * 100))}%
            </span>
          </figcaption>
          <blockquote>{citation.quote}</blockquote>
          <p className="muted">
            This is the exact indexed passage behind citation [{citation.index}].
          </p>
        </figure>
      ) : (
        <div className="state state--empty">
          <p className="state__title">No source open</p>
          <p>Choose a numbered citation or a source chip to read the full passage here.</p>
        </div>
      )}
    </aside>
  );
}

export function Ask() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [documentState, setDocumentState] = useState<LoadState>("loading");
  const [documentError, setDocumentError] = useState<string | null>(null);
  const [scope, setScope] = useState<string[]>([]);

  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [historyState, setHistoryState] = useState<LoadState>("loading");
  const [historyError, setHistoryError] = useState<string | null>(null);
  const [historyNonce, setHistoryNonce] = useState(0);

  const [activeId, setActiveId] = useState<string | null>(null);
  const [conversation, setConversation] = useState<ConversationDetail | null>(null);
  const [conversationState, setConversationState] = useState<ConversationState>("idle");
  const [conversationError, setConversationError] = useState<string | null>(null);

  const [question, setQuestion] = useState("");
  const [asking, setAsking] = useState(false);
  const [askError, setAskError] = useState<string | null>(null);
  const [activeCitation, setActiveCitation] = useState<Citation | null>(null);

  const messagesRef = useRef<HTMLDivElement>(null);
  const questionRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    let active = true;
    listDocuments()
      .then((items) => {
        if (!active) {
          return;
        }
        setDocuments(items);
        setDocumentState("ready");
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
    let active = true;
    listConversations()
      .then((items) => {
        if (!active) {
          return;
        }
        setConversations(items);
        setHistoryState("ready");
      })
      .catch((error: unknown) => {
        if (!active) {
          return;
        }
        setHistoryState("error");
        setHistoryError(errorMessage(error));
      });
    return () => {
      active = false;
    };
  }, [historyNonce]);

  useEffect(() => {
    if (!activeId) {
      return;
    }

    const id = activeId;
    let active = true;

    getConversation(id)
      .then((detail) => {
        if (!active) {
          return;
        }
        setConversation(detail);
        setConversationState("ready");
      })
      .catch((error: unknown) => {
        if (!active) {
          return;
        }
        setConversation(null);
        setConversationState("error");
        setConversationError(errorMessage(error));
      });

    return () => {
      active = false;
    };
  }, [activeId]);

  useEffect(() => {
    if (messagesRef.current) {
      messagesRef.current.scrollTop = messagesRef.current.scrollHeight;
    }
  }, [conversation?.messages.length, asking]);

  function openConversation(id: string) {
    setActiveId(id);
    setConversationState("loading");
    setConversationError(null);
    setActiveCitation(null);
    setAskError(null);
  }

  function startNew() {
    setActiveId(null);
    setConversation(null);
    setConversationState("idle");
    setConversationError(null);
    setQuestion("");
    setAskError(null);
    setActiveCitation(null);
    questionRef.current?.focus();
  }

  function toggleScope(documentId: string) {
    setScope((current) =>
      current.includes(documentId)
        ? current.filter((id) => id !== documentId)
        : [...current, documentId],
    );
  }

  function pickSample(sample: string) {
    setQuestion(sample);
    questionRef.current?.focus();
  }

  async function removeConversation(event: MouseEvent, id: string) {
    event.stopPropagation();
    if (!window.confirm("Delete this conversation and its messages?")) {
      return;
    }
    try {
      await deleteConversation(id);
      setConversations((current) => current.filter((item) => item.id !== id));
      if (activeId === id) {
        startNew();
      }
    } catch (error) {
      setHistoryError(errorMessage(error));
      setHistoryState("error");
    }
  }

  async function handleAsk(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = question.trim();
    if (!text || asking) {
      return;
    }

    setAsking(true);
    setAskError(null);
    try {
      const updated = await askQuestion(text, scope, activeId);
      setConversation(updated);
      setConversationState("ready");
      setActiveId(updated.id);
      setQuestion("");
      setConversations((current) => [
        summaryOf(updated),
        ...current.filter((item) => item.id !== updated.id),
      ]);
      setHistoryState("ready");
      const last = updated.messages.at(-1);
      setActiveCitation(last?.citations[0] ?? null);
    } catch (error) {
      setAskError(errorMessage(error));
    } finally {
      setAsking(false);
    }
  }

  const messages = conversation?.messages ?? [];
  const scopeLocked = Boolean(activeId);
  const canAsk = documents.length > 0 && question.trim().length > 0 && !asking;
  const currentScope = conversation ? conversation.document_ids : scope;

  return (
    <main className="shell ask">
      <header className="topbar">
        <Link className="wordmark" href="/">
          DocuMind
        </Link>
        <div className="topbar__right">
          <p className="topbar__note">Cited answers, local-first</p>
          <Link className="topbar__link" href="/ask" aria-current="page">
            Ask
          </Link>
          <Link className="topbar__link" href="/workspace">
            Workspace
          </Link>
          <Link className="topbar__link" href="/study">
            Study
          </Link>
        </div>
      </header>

      <div className="workspace__head">
        <h1 className="workspace__title">Ask the documents</h1>
        <p className="workspace__lede">
          Every answer comes from the indexed passages and carries a citation. Open a number to
          read the exact source before you trust the claim.
        </p>
      </div>

      <div className="ask__grid">
        <aside className="panel ask__history" aria-labelledby="history-title">
          <div className="panel__head">
            <h2 className="panel__title" id="history-title">
              History
            </h2>
            <button type="button" className="button button--ghost" onClick={startNew}>
              New
            </button>
          </div>

          {historyState === "loading" ? (
            <div className="skeleton" aria-hidden="true">
              <span />
              <span />
              <span />
            </div>
          ) : null}

          {historyState === "error" ? (
            <div className="state state--error" role="alert">
              <p className="state__title">History could not load</p>
              <p>{historyError}</p>
              <button
                type="button"
                className="button button--ghost"
                onClick={() => {
                  setHistoryError(null);
                  setHistoryState("loading");
                  setHistoryNonce((value) => value + 1);
                }}
              >
                Try again
              </button>
            </div>
          ) : null}

          {historyState === "ready" && conversations.length === 0 ? (
            <div className="state state--empty">
              <p className="state__title">No conversations yet</p>
              <p>Ask a first question and it will be saved here.</p>
            </div>
          ) : null}

          {historyState === "ready" && conversations.length > 0 ? (
            <ul className="history-list">
              {conversations.map((item) => (
                <li key={item.id}>
                  <div className={`history-item ${item.id === activeId ? "is-active" : ""}`}>
                    <button
                      type="button"
                      className="history-item__open"
                      onClick={() => openConversation(item.id)}
                    >
                      <span className="history-item__title">{item.title}</span>
                      <span className="history-item__meta">
                        {item.message_count} messages · {formatDate(item.updated_at)}
                      </span>
                    </button>
                    <button
                      type="button"
                      className="history-item__delete"
                      aria-label={`Delete conversation: ${item.title}`}
                      onClick={(event) => removeConversation(event, item.id)}
                    >
                      ×
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          ) : null}
        </aside>

        <section className="panel ask__chat" aria-labelledby="chat-title">
          <div className="panel__head">
            <h2 className="panel__title" id="chat-title">
              {conversation ? conversation.title : "New question"}
            </h2>
            <span className="muted">{scopeLabel(currentScope, documents)}</span>
          </div>

          {!scopeLocked ? (
            <details className="scope">
              <summary>
                Scope: <strong>{scopeLabel(scope, documents)}</strong>
              </summary>
              {documentState === "loading" ? <p className="muted">Loading documents…</p> : null}
              {documentState === "error" ? (
                <p className="notice notice--error" role="alert">
                  {documentError}
                </p>
              ) : null}
              {documentState === "ready" && documents.length === 0 ? (
                <p className="muted">
                  No documents are indexed yet.{" "}
                  <Link href="/workspace">Upload one in the workspace</Link> to ask a question.
                </p>
              ) : null}
              {documents.length > 0 ? (
                <div className="scope__options">
                  {documents.map((document) => (
                    <label className="scope__option" key={document.id}>
                      <input
                        type="checkbox"
                        checked={scope.includes(document.id)}
                        onChange={() => toggleScope(document.id)}
                      />
                      <span>{document.filename}</span>
                    </label>
                  ))}
                  <p className="muted scope__hint">
                    Leave every box clear to search all indexed documents.
                  </p>
                </div>
              ) : null}
            </details>
          ) : null}

          <div className="chat" ref={messagesRef} aria-live="polite">
            {conversationState === "loading" ? (
              <div className="skeleton" aria-hidden="true">
                <span />
                <span />
                <span />
              </div>
            ) : null}

            {conversationState === "error" ? (
              <div className="state state--error" role="alert">
                <p className="state__title">This conversation could not load</p>
                <p>{conversationError}</p>
                <button type="button" className="button button--ghost" onClick={startNew}>
                  Start a new question
                </button>
              </div>
            ) : null}

            {conversationState === "idle" ? (
              <div className="state state--empty">
                <p className="state__title">Ask about anything you have indexed</p>
                <p>Answers quote the closest passages and show where they came from.</p>
                <div className="samples">
                  {SAMPLE_QUESTIONS.map((sample) => (
                    <button
                      key={sample}
                      type="button"
                      className="sample"
                      onClick={() => pickSample(sample)}
                    >
                      {sample}
                    </button>
                  ))}
                </div>
              </div>
            ) : null}

            {conversationState === "ready" && messages.length === 0 ? (
              <div className="state state--empty">
                <p className="state__title">No messages yet</p>
                <p>Ask the first question below.</p>
              </div>
            ) : null}

            {messages.map((message) => (
              <article className={`turn turn--${message.role}`} key={message.id}>
                <p className="turn__role">{message.role === "user" ? "You" : "DocuMind"}</p>
                <div className="bubble">
                  {message.role === "assistant" ? (
                    <Answer message={message} onCite={setActiveCitation} />
                  ) : (
                    <p className="bubble__text">{message.content}</p>
                  )}
                  {message.role === "assistant" && message.citations.length > 0 ? (
                    <div className="sources" aria-label="Sources for this answer">
                      {message.citations.map((citation) => (
                        <button
                          key={citation.chunk_id}
                          type="button"
                          className="source-chip"
                          onClick={() => setActiveCitation(citation)}
                        >
                          [{citation.index}] {citation.document_name} · p.{citation.page}
                        </button>
                      ))}
                    </div>
                  ) : null}
                </div>
              </article>
            ))}

            {asking ? (
              <p className="searching" role="status">
                Searching the local index…
              </p>
            ) : null}
          </div>

          <form className="ask__form" onSubmit={handleAsk}>
            <label className="sr-only" htmlFor="question">
              Your question
            </label>
            <textarea
              id="question"
              ref={questionRef}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              rows={3}
              maxLength={2000}
              placeholder={
                documents.length > 0
                  ? "Ask a question about these documents…"
                  : "Index a document first, then ask about it."
              }
              disabled={documents.length === 0 || asking}
            />
            {askError ? (
              <p className="notice notice--error" role="alert">
                {askError}
              </p>
            ) : null}
            <div className="ask__actions">
              <span className="muted">
                {documents.length > 0
                  ? `${documents.length} indexed ${documents.length === 1 ? "document" : "documents"} · answers cite a page`
                  : "The mock answer provider runs without a key."}
              </span>
              <button type="submit" className="button" disabled={!canAsk}>
                {asking ? "Searching…" : "Ask"}
              </button>
            </div>
          </form>
        </section>

        <SourcePanel citation={activeCitation} onClear={() => setActiveCitation(null)} />
      </div>
    </main>
  );
}
