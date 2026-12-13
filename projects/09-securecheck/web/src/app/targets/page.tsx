import Link from "next/link";

import { TargetOnboarding } from "@/components/target-onboarding";

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function TargetsPage() {
  return (
    <main className="shell">
      <header className="masthead">
        <Link className="wordmark" href="/">
          SecureCheck
        </Link>
        <p className="masthead__note">Authorised, passive website assessment</p>
        <nav className="masthead__nav" aria-label="Primary">
          <Link className="masthead__link" href="/">
            Overview
          </Link>
          <Link className="masthead__link" href="/dependencies">
            Dependencies
          </Link>
          <a className="masthead__link" href={`${apiUrl}/docs`}>
            API reference
          </a>
        </nav>
      </header>

      <section className="onboard" aria-labelledby="onboard-title">
        <div className="onboard__intro">
          <p className="kicker">Step one · prove the domain is yours</p>
          <h1 id="onboard-title" className="opening__title">
            Add a target, then prove you own it.
          </h1>
          <p className="lede">
            A target can be added straight away, but it stays locked until the ownership challenge
            passes. The gate is enforced by the API: a scan request for an unverified target is
            refused even if the interface is bypassed.
          </p>
        </div>

        <TargetOnboarding />
      </section>

      <footer className="foot">
        <p>Ownership verification, passive checks and dependency risk are live; PDF export is next.</p>
        <a href={`${apiUrl}/docs`}>FastAPI reference</a>
      </footer>
    </main>
  );
}
