"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";

import {
  listDependencyReports,
  scanDependencies,
  type DependencyReport,
} from "@/lib/api";

const ecosystemLabel: Record<string, string> = {
  npm: "npm · package.json",
  pypi: "PyPI · requirements.txt",
};

function formatDate(value: string): string {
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

export function DependencyUpload() {
  const inputRef = useRef<HTMLInputElement>(null);
  const [report, setReport] = useState<DependencyReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    listDependencyReports()
      .then((items) => {
        if (active) {
          setReport(items[0] ?? null);
          setLoadError(null);
        }
      })
      .catch((error: unknown) => {
        if (active) {
          setLoadError(
            error instanceof Error ? error.message : "Could not load the latest dependency report.",
          );
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) {
      setFormError("Choose a package.json or requirements.txt file first.");
      return;
    }
    setUploading(true);
    setFormError(null);
    try {
      const scanned = await scanDependencies(file);
      setReport(scanned);
      setFile(null);
      if (inputRef.current) {
        inputRef.current.value = "";
      }
    } catch (error: unknown) {
      setFormError(error instanceof Error ? error.message : "The file could not be scanned.");
    } finally {
      setUploading(false);
    }
  }

  return (
    <div className="onboard__content">
      <form className="onboard__panel" onSubmit={handleSubmit}>
        <div className="onboard__field">
          <label htmlFor="dependency-file">Dependency manifest</label>
          <input
            id="dependency-file"
            ref={inputRef}
            type="file"
            accept=".json,.txt"
            onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          />
          <p className="onboard__hint">
            Upload a <code>package.json</code> or <code>requirements.txt</code>. The declared
            versions are read once and matched against a bundled advisory snapshot. Nothing is
            installed, downloaded or executed.
          </p>
        </div>
        {formError ? (
          <p className="form-error" role="alert">
            {formError}
          </p>
        ) : null}
        <div className="target__actions">
          <button className="button button--primary" type="submit" disabled={uploading}>
            {uploading ? "Checking dependencies…" : "Check dependencies"}
          </button>
        </div>
      </form>

      <section aria-labelledby="dependency-result-title" aria-live="polite">
        <h2 id="dependency-result-title" className="report__heading">
          Latest result
        </h2>
        {loading ? (
          <p className="onboard__state">Loading the latest dependency report…</p>
        ) : loadError && !report ? (
          <p className="notice notice--error" role="alert">
            {loadError}
          </p>
        ) : report ? (
          <>
            <dl className="report__meta">
              <div>
                <dt>File</dt>
                <dd>{report.filename}</dd>
              </div>
              <div>
                <dt>Manifest</dt>
                <dd>{ecosystemLabel[report.ecosystem] ?? report.ecosystem}</dd>
              </div>
              <div>
                <dt>Packages read</dt>
                <dd>{report.package_count}</dd>
              </div>
              <div>
                <dt>Checked</dt>
                <dd>{formatDate(report.created_at)} UTC</dd>
              </div>
            </dl>

            {report.findings.length === 0 ? (
              <p className="report__empty">
                No known advisories matched these declared versions. That is a snapshot result, not
                a guarantee: keep the manifest updated and treat the fixed versions below as a
                floor when one appears.
              </p>
            ) : (
              <>
                <p className="lede">
                  {report.findings.length}{" "}
                  {report.findings.length === 1 ? "finding needs" : "findings need"} attention,
                  ordered by severity. Each names the package, the version you declared and the
                  version that carries the fix.
                </p>
                <ol className="findings">
                  {report.findings.map((finding) => (
                    <li
                      key={`${finding.package}-${finding.advisory_id}`}
                      className="finding"
                    >
                      <div className="finding__head">
                        <h3>{finding.title}</h3>
                        <span className={severityClass(finding.severity)}>
                          {finding.severity}
                        </span>
                      </div>
                      <p className="finding__evidence">
                        <code>
                          {finding.package} {finding.installed_version}
                        </code>{" "}
                        ({finding.advisory_id}) — {finding.detail}
                      </p>
                      <p className="finding__fix">
                        <span>Fix</span> {finding.remediation}
                      </p>
                    </li>
                  ))}
                </ol>
              </>
            )}

            {report.skipped.length > 0 ? (
              <div className="notice notice--info">
                <strong>Not checked</strong>
                <ul className="report__skipped">
                  {report.skipped.map((item) => (
                    <li key={item}>{item}</li>
                  ))}
                </ul>
              </div>
            ) : null}
          </>
        ) : (
          <p className="report__empty">
            No dependency report yet. Upload a manifest above to see known advisories, their
            severity and the version that fixes each one.
          </p>
        )}
      </section>
    </div>
  );
}
