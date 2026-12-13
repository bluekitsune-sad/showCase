import Link from "next/link";

import { DependencyUpload } from "@/components/dependency-upload";

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export const metadata = {
  title: "Dependency risk · SecureCheck",
};

export default function DependenciesPage() {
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
          <a className="masthead__link" href={`${apiUrl}/docs`}>
            API reference
          </a>
        </nav>
      </header>

      <section className="onboard" aria-labelledby="dependencies-title">
        <div className="onboard__intro">
          <p className="kicker">Step three · the packages you already ship</p>
          <h1 id="dependencies-title" className="opening__title">
            Read the manifest, not the network.
          </h1>
          <p className="lede">
            Upload the dependency file from a project and SecureCheck compares the declared
            versions against a small bundled snapshot of published advisories. Each finding names a
            severity, the advisory and the fixed version to reach for. No package is installed and
            no registry is queried.
          </p>
        </div>

        <DependencyUpload />
      </section>

      <footer className="foot">
        <p>
          Evidence is advisory data, not a verdict on your site. The snapshot only knows the
          packages it ships with; anything else is listed as not checked.
        </p>
        <a href={`${apiUrl}/docs`}>FastAPI reference</a>
      </footer>
    </main>
  );
}
