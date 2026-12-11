"use client";

import { useEffect, useState } from "react";

import { getHealth, type Health } from "@/lib/api";

type State =
  | { kind: "checking" }
  | { kind: "online"; health: Health }
  | { kind: "offline"; message: string };

export function HealthStatus() {
  const [state, setState] = useState<State>({ kind: "checking" });

  useEffect(() => {
    let active = true;
    getHealth()
      .then((health) => {
        if (active) {
          setState({ kind: "online", health });
        }
      })
      .catch((error: unknown) => {
        if (active) {
          const message = error instanceof Error ? error.message : "The local API is not responding.";
          setState({ kind: "offline", message });
        }
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className={`health health--${state.kind}`} role="status" aria-live="polite">
      <span className="health__dot" aria-hidden="true" />
      {state.kind === "checking" && <span>Checking the local API…</span>}
      {state.kind === "online" && (
        <span>
          API online · v{state.health.version} ·{" "}
          {state.health.mock_mode ? "mock explainer" : state.health.environment}
        </span>
      )}
      {state.kind === "offline" && (
        <span>API offline. Start it with <code>make api</code>, then reload.</span>
      )}
    </div>
  );
}
