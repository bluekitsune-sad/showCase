import Link from "next/link";

import { HealthStatus } from "@/components/health-status";

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const coverage = [
  {
    label: "Transport",
    detail: "The certificate, its expiry, and whether the protocols offered still belong in 2026.",
  },
  {
    label: "Headers",
    detail: "The browser rules that stop injected scripts and keep other sites out of your pages.",
  },
  {
    label: "Cookies",
    detail: "Whether session cookies are marked private, and whether they travel only over HTTPS.",
  },
  {
    label: "DNS",
    detail: "The public records a stranger can read about your domain before they visit it.",
  },
  {
    label: "Dependency risk",
    detail: "Known advisories in the packages your project already declares, with a fixed version to reach for.",
  },
];

export default function Home() {
  return (
    <main className="shell">
      <header className="masthead">
        <Link className="wordmark" href="/">
          SecureCheck
        </Link>
        <p className="masthead__note">Authorised, passive website assessment</p>
        <nav className="masthead__nav" aria-label="Primary">
          <Link className="masthead__link" href="/targets">
            Targets
          </Link>
          <Link className="masthead__link" href="/dependencies">
            Dependencies
          </Link>
          <a className="masthead__link" href={`${apiUrl}/docs`}>
            API reference
          </a>
        </nav>
      </header>

      <section className="opening" aria-labelledby="opening-title">
        <div className="opening__copy">
          <p className="kicker">For the people who run the site, not a security team</p>
          <h1 id="opening-title" className="opening__title">
            A calm read on what is exposed, and what to fix first.
          </h1>
          <p className="lede">
            SecureCheck proves you control a domain, then looks only at what the outside world can
            already see: the certificate, the headers, the cookies, the DNS records and the
            dependencies you declare. No exploitation, no guessing, no scare tactics — a graded
            report with the first three things worth doing.
          </p>
          <HealthStatus />
        </div>

        <aside className="graded" aria-labelledby="graded-title">
          <div className="graded__head">
            <p className="graded__label" id="graded-title">
              How a result reads
            </p>
            <p className="graded__grade" aria-label="Illustrative grade: B">
              B
            </p>
          </div>
          <p className="graded__headline">Solid foundations, two fixes before launch.</p>
          <ul className="graded__list">
            <li className="graded__item graded__item--pass">
              <span className="graded__mark" aria-hidden="true" />
              <span>
                <strong>Certificate and TLS</strong>
                <em>Valid, auto-renewing, modern protocols only.</em>
              </span>
            </li>
            <li className="graded__item graded__item--watch">
              <span className="graded__mark" aria-hidden="true" />
              <span>
                <strong>Content-Security-Policy</strong>
                <em>Missing. A small header change shrinks the blast radius of a script injection.</em>
              </span>
            </li>
            <li className="graded__item graded__item--watch">
              <span className="graded__mark" aria-hidden="true" />
              <span>
                <strong>Session cookie flags</strong>
                <em>Marked <code>Secure</code> but not <code>HttpOnly</code>.</em>
              </span>
            </li>
          </ul>
          <p className="graded__foot">
            An illustration of the report. Every check is passive and every finding names a fix.
          </p>
        </aside>
      </section>

      <section className="coverage" aria-labelledby="coverage-title">
        <div className="coverage__intro">
          <h2 id="coverage-title">What the assessment covers</h2>
          <p>
            Five areas a small site can get wrong, described in the order a reader cares about them
            rather than the order a scanner lists them.
          </p>
        </div>
        <dl className="coverage__list">
          {coverage.map((entry) => (
            <div className="coverage__row" key={entry.label}>
              <dt>{entry.label}</dt>
              <dd>{entry.detail}</dd>
            </div>
          ))}
        </dl>
      </section>

      <section className="trust" aria-labelledby="trust-title">
        <h2 id="trust-title">Before you start</h2>
        <p>
          SecureCheck only assesses assets you own or have written permission to test. Every target
          must pass an ownership challenge before a single check runs, and the API refuses to scan a
          domain that has not been verified — the block is enforced on the server, not hidden in the
          interface.
        </p>
        <p className="trust__rule">
          Scanning someone else&rsquo;s site without permission is not a feature here. Use it on your
          own property, or on a client&rsquo;s with their agreement in writing.
        </p>
      </section>

      <footer className="foot">
        <p>Ownership verification, passive checks, dependency risk and the graded report are live; PDF export is next.</p>
        <a href={`${apiUrl}/docs`}>FastAPI reference</a>
      </footer>
    </main>
  );
}
