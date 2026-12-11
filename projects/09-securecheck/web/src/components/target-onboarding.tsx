"use client";

import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState, type FormEvent } from "react";

import {
  createScan,
  createTarget,
  listTargets,
  verifyTarget,
  type Target,
  type TargetState,
  type VerificationMethod,
} from "@/lib/api";

const methods: { value: VerificationMethod; label: string; hint: string }[] = [
  {
    value: "dns_txt",
    label: "DNS TXT record",
    hint: "Add one record at your DNS host. Nothing to upload or deploy.",
  },
  {
    value: "http_file",
    label: "File on the site",
    hint: "Serve a small text file from a path under the domain.",
  },
];

const stateLabel: Record<TargetState, string> = {
  pending: "Pending",
  verified: "Verified",
  failed: "Failed",
};

const methodLabel: Record<VerificationMethod, string> = {
  dns_txt: "DNS TXT record",
  http_file: "File on the site",
};

type Notice = { kind: "info" | "success" | "error"; text: string };

export function TargetOnboarding() {
  const router = useRouter();
  const [targets, setTargets] = useState<Target[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [domain, setDomain] = useState("");
  const [method, setMethod] = useState<VerificationMethod>("dns_txt");
  const [adding, setAdding] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [notices, setNotices] = useState<Record<string, Notice>>({});

  const load = useCallback(async () => {
    setLoading(true);
    setLoadError(null);
    try {
      setTargets(await listTargets());
    } catch (error: unknown) {
      setLoadError(error instanceof Error ? error.message : "Could not load your targets.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    listTargets()
      .then((items) => {
        if (active) {
          setTargets(items);
          setLoadError(null);
        }
      })
      .catch((error: unknown) => {
        if (active) {
          setLoadError(error instanceof Error ? error.message : "Could not load your targets.");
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

  function setNotice(id: string, notice: Notice) {
    setNotices((current) => ({ ...current, [id]: notice }));
  }

  function replaceTarget(updated: Target) {
    setTargets((current) => current.map((item) => (item.id === updated.id ? updated : item)));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setFormError(null);
    setAdding(true);
    try {
      const created = await createTarget(domain.trim(), method);
      setTargets((current) => [created, ...current]);
      setDomain("");
      setNotice(created.id, {
        kind: "info",
        text: "Target added. Prove ownership below, then scanning unlocks.",
      });
    } catch (error: unknown) {
      setFormError(error instanceof Error ? error.message : "Could not add the target.");
    } finally {
      setAdding(false);
    }
  }

  async function handleVerify(target: Target) {
    setBusyId(target.id);
    try {
      const result = await verifyTarget(target.id);
      replaceTarget(result.target);
      setNotice(target.id, {
        kind: result.verified ? "success" : "error",
        text: result.message,
      });
    } catch (error: unknown) {
      setNotice(target.id, {
        kind: "error",
        text: error instanceof Error ? error.message : "Could not run the verification check.",
      });
    } finally {
      setBusyId(null);
    }
  }

  async function handleScan(target: Target) {
    setBusyId(target.id);
    try {
      const scan = await createScan(target.id);
      setNotice(target.id, {
        kind: "success",
        text: `Scan complete with grade ${scan.grade ?? "—"}. Opening the report…`,
      });
      router.push(`/scans/${scan.id}`);
    } catch (error: unknown) {
      setNotice(target.id, {
        kind: "error",
        text: error instanceof Error ? error.message : "Could not start the scan.",
      });
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div className="onboard__content">
      <form className="onboard__panel" onSubmit={handleSubmit}>
        <div className="onboard__field">
          <label htmlFor="domain">Domain you own</label>
          <input
            id="domain"
            name="domain"
            type="text"
            inputMode="url"
            autoComplete="url"
            placeholder="example.com"
            value={domain}
            onChange={(event) => setDomain(event.target.value)}
            required
            aria-describedby="domain-hint"
          />
          <p id="domain-hint" className="onboard__hint">
            The bare domain is enough. A scheme, path or www prefix is trimmed.
          </p>
        </div>

        <fieldset className="onboard__methods">
          <legend>How will you prove ownership?</legend>
          {methods.map((option) => (
            <label key={option.value} className="onboard__method">
              <input
                type="radio"
                name="method"
                value={option.value}
                checked={method === option.value}
                onChange={() => setMethod(option.value)}
              />
              <span>
                <strong>{option.label}</strong>
                <em>{option.hint}</em>
              </span>
            </label>
          ))}
        </fieldset>

        {formError && (
          <p className="form-error" role="alert">
            {formError}
          </p>
        )}

        <button type="submit" className="button button--primary" disabled={adding}>
          {adding ? "Adding target…" : "Add target"}
        </button>
      </form>

      {loading && (
        <p className="onboard__state" role="status">
          Loading your targets…
        </p>
      )}

      {!loading && loadError && (
        <div className="onboard__state onboard__state--error" role="alert">
          <p>{loadError}</p>
          <button type="button" className="button" onClick={() => void load()}>
            Try again
          </button>
        </div>
      )}

      {!loading && !loadError && targets.length === 0 && (
        <div className="onboard__state">
          <p>No targets yet. Add a domain you own to begin the ownership challenge.</p>
        </div>
      )}

      {!loading && !loadError && targets.length > 0 && (
        <ul className="targets">
          {targets.map((target) => {
            const notice = notices[target.id];
            const busy = busyId === target.id;
            return (
              <li key={target.id} className="target">
                <div className="target__head">
                  <div>
                    <h3>{target.domain}</h3>
                    <p className="target__method">{methodLabel[target.method]}</p>
                  </div>
                  <span className={`badge badge--${target.state}`}>{stateLabel[target.state]}</span>
                </div>

                <div className="target__challenge">
                  <p className="target__label">Ownership challenge</p>
                  {target.challenge.method === "dns_txt" ? (
                    <dl>
                      <dt>Type</dt>
                      <dd>
                        <code>{target.challenge.record_type}</code>
                      </dd>
                      <dt>Name</dt>
                      <dd>
                        <code>{target.challenge.record_name}</code>
                      </dd>
                      <dt>Value</dt>
                      <dd>
                        <code>{target.challenge.record_value}</code>
                      </dd>
                    </dl>
                  ) : (
                    <dl>
                      <dt>File URL</dt>
                      <dd>
                        <code>{target.challenge.file_url}</code>
                      </dd>
                      <dt>Contents</dt>
                      <dd>
                        <code>{target.challenge.file_content}</code>
                      </dd>
                    </dl>
                  )}
                  <p className="target__hint">{target.challenge.instructions}</p>
                </div>

                {target.verification_error && <p className="target__error">{target.verification_error}</p>}

                {notice && (
                  <p
                    className={`notice notice--${notice.kind}`}
                    role={notice.kind === "error" ? "alert" : "status"}
                  >
                    {notice.text}
                  </p>
                )}

                <div className="target__actions">
                  <button
                    type="button"
                    className="button button--primary"
                    onClick={() => void handleVerify(target)}
                    disabled={busy}
                  >
                    {target.state === "verified" ? "Re-check ownership" : "Verify ownership"}
                  </button>
                  <button
                    type="button"
                    className="button"
                    onClick={() => void handleScan(target)}
                    disabled={busy}
                  >
                    Start passive scan
                  </button>
                </div>

                {target.scan_blocked && (
                  <p className="target__block">
                    Scanning stays blocked on the server until ownership is verified.
                  </p>
                )}
              </li>
            );
          })}
        </ul>
      )}
    </div>
  );
}
