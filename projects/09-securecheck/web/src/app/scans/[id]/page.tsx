import Link from "next/link";

import {
  getScan,
  getScanDiff,
  type Check,
  type Finding,
  type RemediationStep,
  type ScanDetail,
  type ScanDiff,
} from "@/lib/api";

export const dynamic = "force-dynamic";

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const categories: { key: string; label: string }[] = [
  { key: "dns", label: "DNS records" },
  { key: "tls", label: "Transport and certificates" },
  { key: "headers", label: "Security headers" },
  { key: "cookies", label: "Cookies" },
  { key: "configuration", label: "Public configuration" },
];

const statusLabel: Record<string, string> = {
  pass: "Pass",
  warn: "Warn",
  fail: "Fail",
};

function formatDate(value: string | null): string {
  if (!value) {
    return "In progress";
  }
  return new Date(value).toLocaleString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "UTC",
  });
}

function severityClass(severity: string): string {
  if (severity === "high" || severity === "medium" || severity === "low") {
    return `severity severity--${severity}`;
  }
  return "severity";
}

function Findings({ findings }: { findings: Finding[] }) {
  if (findings.length === 0) {
    return (
      <p className="report__empty">
        No findings. Every passive check in this pass came back clean.
      </p>
    );
  }

  return (
    <ol className="findings">
      {findings.map((finding) => (
        <li key={finding.id} className="finding">
          <div className="finding__head">
            <h3>{finding.title}</h3>
            <span className={severityClass(finding.severity)}>{finding.severity}</span>
          </div>
          <p className="finding__evidence">{finding.evidence}</p>
          {finding.explanation ? (
            <p className="finding__explanation">
              <span>In plain English</span> {finding.explanation}
            </p>
          ) : null}
          <p className="finding__fix">
            <span>Fix</span> {finding.remediation}
          </p>
        </li>
      ))}
    </ol>
  );
}

function FixFirst({ steps }: { steps: RemediationStep[] }) {
  return (
    <section className="report__section" aria-labelledby="fix-first-title">
      <h2 id="fix-first-title" className="report__heading">
        Fix first
      </h2>
      {steps.length === 0 ? (
        <p className="report__empty">
          Nothing to fix. Every passive check in this pass came back clean, so there is no
          remediation plan for this scan.
        </p>
      ) : (
        <>
          <p className="plan__intro">
            Work down this list in order. High-severity items come first, and each step reuses the
            fix from the finding below.
          </p>
          <ol className="plan">
            {steps.map((step) => (
              <li key={step.priority} className="plan__item">
                <span className="plan__number" aria-hidden="true">
                  {step.priority}
                </span>
                <div className="plan__body">
                  <div className="plan__head">
                    <h3 className="plan__title">
                      <span className="sr-only">Step {step.priority}: </span>
                      {step.title}
                    </h3>
                    <span className={severityClass(step.severity)}>{step.severity}</span>
                  </div>
                  <p className="plan__fix">{step.remediation}</p>
                </div>
              </li>
            ))}
          </ol>
        </>
      )}
    </section>
  );
}

function CheckList({ checks }: { checks: Check[] }) {
  return (
    <ul className="checks">
      {checks.map((check) => (
        <li key={check.id} className={`check check--${check.status}`}>
          <div className="check__head">
            <span className="check__name">{check.name}</span>
            <span className="check__status">{statusLabel[check.status] ?? check.status}</span>
          </div>
          <p className="check__summary">{check.summary}</p>
          <p className="check__detail">{check.detail}</p>
        </li>
      ))}
    </ul>
  );
}

function ChangeList({
  findings,
  empty,
}: {
  findings: Finding[];
  empty: string;
}) {
  if (findings.length === 0) {
    return <p className="report__empty">{empty}</p>;
  }
  return (
    <ul className="changes__list">
      {findings.map((finding) => (
        <li key={finding.id} className="changes__item">
          <span className={severityClass(finding.severity)}>{finding.severity}</span>
          <span>{finding.title}</span>
        </li>
      ))}
    </ul>
  );
}

function Changes({ diff }: { diff: ScanDiff }) {
  if (!diff.previous_scan_id) {
    return (
      <section className="report__section" aria-labelledby="changes-title">
        <h2 id="changes-title" className="report__heading">
          Changes since the previous scan
        </h2>
        <p className="report__empty">
          This is the first completed scan for this target, so there is no earlier run to compare
          against yet.
        </p>
      </section>
    );
  }

  const changeLabel =
    diff.score_change === null
      ? "The risk score could not be compared."
      : diff.score_change === 0
        ? "The risk score is unchanged"
        : diff.score_change > 0
          ? `The risk score rose ${diff.score_change} points`
          : `The risk score fell ${Math.abs(diff.score_change)} points`;

  return (
    <section className="report__section" aria-labelledby="changes-title">
      <h2 id="changes-title" className="report__heading">
        Changes since the previous scan
      </h2>
      <p className="changes__summary">
        {changeLabel} ({diff.previous_score ?? "—"} → {diff.current_score ?? "—"}).{" "}
        {diff.persisting_count}{" "}
        {diff.persisting_count === 1 ? "finding carries" : "findings carry"} over from the previous
        run.
      </p>
      <div className="changes__grid">
        <div className="changes__group">
          <h3 className="report__group-title">New findings ({diff.new_findings.length})</h3>
          <ChangeList
            findings={diff.new_findings}
            empty="No new findings appeared since the previous scan."
          />
        </div>
        <div className="changes__group">
          <h3 className="report__group-title">Resolved findings ({diff.resolved_findings.length})</h3>
          <ChangeList
            findings={diff.resolved_findings}
            empty="Nothing from the previous scan has been resolved yet."
          />
        </div>
      </div>
    </section>
  );
}

function Report({ scan, diff }: { scan: ScanDetail; diff: ScanDiff | null }) {
  const grouped = categories
    .map((category) => ({
      ...category,
      checks: scan.checks.filter((check) => check.category === category.key),
    }))
    .filter((group) => group.checks.length > 0);

  return (
    <>
      <section className="report__summary" aria-labelledby="report-title">
        <div>
          <p className="kicker">Passive assessment</p>
          <h1 id="report-title" className="opening__title report__title">
            {scan.domain}
          </h1>
          <p className="lede">
            {scan.findings.length === 0
              ? "No issues were found in this pass."
              : `${scan.findings.length} ${
                  scan.findings.length === 1 ? "finding needs" : "findings need"
                } attention, ordered by severity.`}{" "}
            Completed {formatDate(scan.finished_at)} UTC. Every check is a read of public
            configuration; nothing was exploited or guessed.
          </p>
        </div>
        <div className="graded">
          <div className="graded__head">
            <p className="graded__label">Header grade</p>
            <p className="graded__grade">{scan.grade ?? "—"}</p>
          </div>
          <div className="graded__risk">
            <div>
              <p className="graded__label">Risk score</p>
              <p className="graded__risk-value">
                {scan.score ?? "—"}
                {scan.score !== null ? <span aria-hidden="true"> / 100</span> : null}
              </p>
            </div>
            <span
              className={`risk-band risk-band--${(scan.risk_band ?? "unknown").toLowerCase()}`}
            >
              {scan.risk_band ?? "Unknown"}
            </span>
          </div>
          <p className="graded__headline">
            {scan.grade === "A"
              ? "The browser-side rules are in good shape."
              : "Some browser-side rules are missing or thin."}
          </p>
          <p className="graded__foot">
            The grade reflects the six security headers checked on the home page response. The risk
            score weighs every finding by severity across headers, transport, cookies, DNS and
            configuration; higher means more to fix.
          </p>
        </div>
      </section>

      {diff ? <Changes diff={diff} /> : null}

      <FixFirst steps={scan.remediation_plan} />

      <section className="report__section" aria-labelledby="findings-title">
        <h2 id="findings-title" className="report__heading">
          What to fix
        </h2>
        <Findings findings={scan.findings} />
      </section>

      <section className="report__section" aria-labelledby="checks-title">
        <h2 id="checks-title" className="report__heading">
          Every check
        </h2>
        <div className="report__groups">
          {grouped.map((group) => (
            <article key={group.key} className="report__group">
              <h3 className="report__group-title">{group.label}</h3>
              <CheckList checks={group.checks} />
            </article>
          ))}
        </div>
      </section>
    </>
  );
}

function FailedReport({ scan }: { scan: ScanDetail }) {
  return (
    <section className="report__summary" aria-labelledby="report-title">
      <div>
        <p className="kicker">Scan failed</p>
        <h1 id="report-title" className="opening__title report__title">
          {scan.domain}
        </h1>
        <p className="lede">
          This scan did not finish, so there is no report to show. No checks or findings were
          stored for this run.
        </p>
        <p className="notice notice--error" role="alert">
          {scan.error ?? "The scan failed without a recorded reason."}
        </p>
        <p>
          <Link className="masthead__link" href="/targets">
            Return to your targets
          </Link>
        </p>
      </div>
      <div className="graded">
        <div className="graded__head">
          <p className="graded__label">Header grade</p>
          <p className="graded__grade">—</p>
        </div>
        <p className="graded__headline">No grade was produced.</p>
        <p className="graded__foot">
          A failed scan has no checks or findings. Run the scan again once the site is reachable.
        </p>
      </div>
    </section>
  );
}

export default async function ScanReportPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  let scan: ScanDetail | null = null;
  let diff: ScanDiff | null = null;
  let error: string | null = null;

  try {
    scan = await getScan(id);
    if (scan.status === "completed") {
      try {
        diff = await getScanDiff(id);
      } catch {
        diff = null;
      }
    }
  } catch (caught: unknown) {
    error = caught instanceof Error ? caught.message : "The report could not be loaded.";
  }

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

      {scan ? (
        scan.status === "failed" ? (
          <FailedReport scan={scan} />
        ) : (
          <Report scan={scan} diff={diff} />
        )
      ) : (
        <section className="onboard" aria-labelledby="report-missing">
          <div className="onboard__intro">
            <p className="kicker">Report unavailable</p>
            <h1 id="report-missing" className="opening__title">
              This scan could not be opened.
            </h1>
            <p className="lede">{error ?? "The scan may have been removed."}</p>
            <p>
              <Link className="masthead__link" href="/targets">
                Return to your targets
              </Link>
            </p>
          </div>
        </section>
      )}

      <footer className="foot">
        <p>Passive checks only. Ownership is verified before a scan runs.</p>
        <Link href="/targets">Back to targets</Link>
      </footer>
    </main>
  );
}
