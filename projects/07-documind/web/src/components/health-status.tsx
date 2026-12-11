"use client";

import { useEffect, useState } from "react";

type HealthPayload = {
  status: string;
  version: string;
  mock_mode: boolean;
  embedding_model: string;
};

type State =
  | { kind: "checking" }
  | { kind: "online"; health: HealthPayload }
  | { kind: "offline" };

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export function HealthStatus() {
  const [state, setState] = useState<State>({ kind: "checking" });

  useEffect(() => {
    const controller = new AbortController();

    async function check() {
      try {
        const response = await fetch(`${apiUrl}/health`, { signal: controller.signal });
        if (!response.ok) {
          throw new Error(`Health check returned ${response.status}`);
        }
        const health = (await response.json()) as HealthPayload;
        setState(health.status === "ok" ? { kind: "online", health } : { kind: "offline" });
      } catch {
        if (!controller.signal.aborted) {
          setState({ kind: "offline" });
        }
      }
    }

    void check();
    return () => controller.abort();
  }, []);

  return (
    <div className={`health health--${state.kind}`} role="status" aria-live="polite">
      <span className="health__dot" aria-hidden="true" />
      {state.kind === "checking" && <span>Checking the local API…</span>}
      {state.kind === "online" && (
        <span>
          API online · v{state.health.version} · {state.health.mock_mode ? "mock model" : "live model"}
        </span>
      )}
      {state.kind === "offline" && (
        <span>
          API not reachable. Start it with <code>make api</code>, then reload.
        </span>
      )}
    </div>
  );
}
