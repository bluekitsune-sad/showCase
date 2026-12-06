import Link from "next/link";

import { HealthStatus } from "@/components/health-status";

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function Home() {
  return (
    <main className="shell">
      <header className="topbar">
        <Link className="wordmark" href="/">
          DocuMind
        </Link>
        <div className="topbar__right">
          <p className="topbar__note">Local-first document reading</p>
          <Link className="topbar__link" href="/workspace">
            Open workspace
          </Link>
          <Link className="topbar__link" href="/ask">
            Ask documents
          </Link>
          <Link className="topbar__link" href="/study">
            Study
          </Link>
        </div>
      </header>

      <section className="hero" aria-labelledby="hero-title">
        <div className="hero__copy">
          <h1 id="hero-title">Ask the document, not the internet.</h1>
          <p className="lede">
            DocuMind reads a PDF or text file on your machine, finds the passages that matter, and
            answers with citations that open the source. No account, no key, and no passage leaves
            the room.
          </p>
          <HealthStatus />
        </div>

        <aside className="citation" aria-labelledby="citation-title">
          <h2 id="citation-title" className="citation__label">
            A cited answer looks like this
          </h2>
          <p className="citation__question">What notice period applies to the renewal?</p>
          <p className="citation__answer">
            Either party may end the agreement with thirty days&rsquo; written notice before the
            renewal date.
            <sup>
              <a href="#source-1" aria-describedby="source-1">
                1
              </a>
            </sup>
          </p>
          <figure className="source" id="source-1">
            <figcaption>Master services agreement · page 4</figcaption>
            <blockquote>
              &ldquo;…renew for a further term of twelve months unless either party gives written
              notice at least thirty (30) days before…&rdquo;
            </blockquote>
          </figure>
          <p className="citation__note">An illustration of the reading view. The citation opens the indexed passage.</p>
        </aside>
      </section>

      <section className="pipeline" aria-labelledby="pipeline-title">
        <h2 id="pipeline-title">How it reads</h2>
        <ol className="pipeline__steps">
          <li>
            <span className="pipeline__index" aria-hidden="true">
              01
            </span>
            <h3>Ingest</h3>
            <p>Upload a PDF or text file. Type and size are checked before anything is stored.</p>
          </li>
          <li>
            <span className="pipeline__index" aria-hidden="true">
              02
            </span>
            <h3>Index</h3>
            <p>
              Paragraph-aware chunks keep their page number. Embeddings are generated locally and
              held in SQLite.
            </p>
          </li>
          <li>
            <span className="pipeline__index" aria-hidden="true">
              03
            </span>
            <h3>Answer</h3>
            <p>
              Questions retrieve the closest passages. The answer names its sources, and a citation
              opens the exact text.
            </p>
          </li>
        </ol>
      </section>

      <footer className="foot">
        <p>FastAPI, Next.js and a local SQLite index.</p>
        <a href={`${apiUrl}/docs`}>API reference</a>
      </footer>
    </main>
  );
}
