# SecureCheck

**Category:** 5 — I need cybersecurity help
**Built for:** Website owners, freelancers, startups and small businesses
**Label:** For individuals & customers
**Status:** In progress
**Folder:** `projects/09-securecheck`
**Stack:** Python 3.11 · FastAPI · Next.js · TypeScript · passive OWASP checks

## The problem

A small business owner has no idea whether their site is configured safely. Enterprise scanners cost more than the site did, report in jargon, and flag things that do not matter. They need a plain-English answer: what is risky, how risky, and what to do first.

## What it does

- Prove you control a domain, then run a passive assessment.
- Read a graded report: TLS, headers, cookies, DNS, dependency risk — each with severity and a fix, explained in plain English.
- Download a PDF you could hand to a client.

## Acceptable use

SecureCheck exists to help people check their own property. Use it only on a domain you own, or on a domain you have explicit written permission to assess.

- Every target must pass an ownership challenge — a DNS TXT record or a file served from the domain — before any check runs.
- The API refuses to scan a target that has not been verified. The block is server-side truth, not a hidden button.
- The tool performs passive inspection only. It does not exploit, fuzz, brute-force, guess credentials, or scan logged-in areas.
- Scanning a third party without permission may be unlawful where you live and is outside the intent of this project.

If you find a problem with someone else's site, report it to them privately rather than pointing this tool at it.

## Scope

**In scope for v1**

- Target onboarding with ownership verification (DNS TXT or file challenge)
- Passive checks: DNS records, TLS certificate and protocols, HTTP security headers, cookie flags, public configuration
- Dependency risk from an uploaded `package.json` or `requirements.txt` against a bundled advisory snapshot
- Risk scoring with prioritised remediation
- AI-assisted explanation per finding, deterministic mock by default
- Scan history with a diff against the previous run
- PDF report export

**Out of scope for v1 (deliberately, and documented)**

- Exploitation, fuzzing, brute force, credential attacks
- Authenticated scanning of logged-in areas
- Continuous monitoring and alerting
- Scanning hosts the user has not verified

## Data model

`User`, `Target` (domain, verification state, token), `Scan`, `Check`, `Finding`, `FindingExplanation`, `DependencyReport`, `Report`.

Seed: three verified demo targets with completed scans, one unverified target to demonstrate the block, and a small dependency file with known advisories.

## Run it locally

The repository has two apps: `api/` (FastAPI) and `web/` (Next.js). Both run without a key; the explainer defaults to a deterministic mock.

```bash
cd projects/09-securecheck
python -m venv .venv && source .venv/bin/activate
pip install -r api/requirements-dev.txt
cp .env.example api/.env
cp .env.example web/.env.local

make api    # http://127.0.0.1:8000 — docs at /docs
make web    # http://localhost:3000
```

Run the checks with `make check`, which runs `ruff check .` and `pytest` in `api/`, then `npm run lint` and `npm run typecheck` in `web/`. The web app installs with `npm install` in `web/` the first time.

To use an OpenAI-compatible explainer instead of the mock, set `SECURECHECK_AI_PROVIDER=openai` and `SECURECHECK_AI_API_KEY` in `api/.env`. The mock needs no key and makes no network call.

## Definition of done

- `make api` and `make web` start from a clean clone
- `ruff check .` and `pytest` pass
- Scanning an unverified target is refused by the API, not just the UI
- Every check is passive and documented in a methodology section
- Report is readable by a non-technical owner
- README states acceptable use clearly

## How it works

The FastAPI service owns verification state and scan results in SQLite; the Next.js app is a thin reading surface over that API. Verification tokens and target ownership are never trusted from the client, and a scan is refused unless the target row is marked verified on the server. Checks are designed to time out and fail soft, so one slow endpoint cannot stall a whole assessment. Findings are graded and scored once, then explained one at a time by the provider interface — mock by default.

### Ownership verification

A target is added with a domain and one of two challenge methods, then starts `pending`. The API generates a unique token and describes the challenge:

- **DNS TXT** — publish the token as a TXT record at `_securecheck-challenge.<domain>`.
- **File** — serve the token as plain text at `https://<domain>/.well-known/securecheck/<token>.txt`.

Calling `POST /targets/{id}/verify` runs the check on the server. On success the target moves to `verified`; on failure it moves to `failed` and keeps the reason and attempt count. `POST /targets/{id}/scans` refuses anything that is not `verified` with a 403, so the block is server-side truth rather than a disabled button.

The demo uses a deterministic mock verifier by default so the flow works with no key and no network: any valid public domain passes except the addresses in `SECURECHECK_VERIFICATION_MOCK_FAIL_DOMAINS`, which demonstrate the failure path. Set `SECURECHECK_VERIFICATION_MODE=real` to read the actual TXT record or served file; that provider also refuses domains that resolve to a private address. The seed ships three verified demo targets and one pending target, so the scan block is visible on first run.

### Passive checks and the report

Requesting a scan creates a record, runs the checks, then stores one row per check and one finding per issue. The report at `/scans/<id>` groups checks by category and lists findings by severity with a plain-language fix.

- **DNS** — public address records, an SPF policy and a DMARC policy.
- **Transport** — certificate validity, explicit probes for TLS 1.0 through 1.3 so legacy support is detected, and an unreachable endpoint reported as its own result rather than a false certificate or protocol failure.
- **Headers** — Content-Security-Policy, Strict-Transport-Security, X-Content-Type-Options, X-Frame-Options, Referrer-Policy and Permissions-Policy. The count missing produces the report grade from A to F.
- **Cookies** — Secure, HttpOnly and SameSite on anything set by the home page; a page that sets no cookies is reported as clean rather than as three missing flags.
- **Public configuration** — HTTP to HTTPS redirect, verbose server banners and a robots.txt policy.

Every request is a bounded read of a public endpoint, with a timeout, and a failure becomes a finding rather than an exception. Nothing is fuzzed, guessed or exploited.

`SECURECHECK_SCAN_MODE` controls the provider. The default, `mock`, returns deterministic results offline, so the demo data produces varied grades and findings with no network. `real` uses dnspython, a TLS handshake and httpx to read the live endpoint, and is opt-in because it touches the network.

### Risk scoring

Each completed scan stores a 0–100 risk score where a higher number means more to fix. Every finding adds a weight by severity — high 25, medium 12, low 5 — capped at 100, so a report with one missing low-severity header stays low while a report with several high findings climbs quickly. The score maps to four bands: Low (0–14), Moderate (15–34), Elevated (35–59) and High (60–100).

The header grade remains a narrow signal about the six browser security headers on the home page response. The risk score is the broader measure: it weighs findings from DNS, transport, cookies and public configuration as well. A failed scan has no score because it produced no findings.

Every completed report opens with a prioritised "Fix first" plan. Each finding becomes one numbered step ordered high, medium, then low severity, reusing that finding's existing remediation text so the owner can work straight down the list. A scan with no findings shows a clean-state message instead of an empty plan.

### Scan history and diffs

Every target keeps its scan history, newest first, on the targets page. Each completed run is compared with the previous completed scan on the same target, matching findings by category and title: the list shows how many findings are new, how many the earlier run had that are now resolved, and how the risk score moved.

Opening a report adds a "Changes since the previous scan" section with the score change, the findings that appeared since the last run and the ones that are now resolved. The first completed scan for a target says so instead of inventing a comparison, and a failed run never counts as the prior completed scan. `GET /targets/{id}/scans/history` returns the list and `GET /scans/{id}/diff` returns the detail for one run.

### Plain-English explanations

Every finding carries a short explanation written for a non-technical owner: what the issue means, why it matters, and what to do. The default provider is a deterministic mock, so the demo explains the actual finding — its evidence and its fix — offline with no key and no spend. Each explanation is stored once per finding, so reopening a report shows the same text instead of regenerating it.

Set `SECURECHECK_AI_PROVIDER=openai` and `SECURECHECK_AI_API_KEY` to use an OpenAI-compatible model instead. If that provider is unset, unreachable or errors, the service falls back to the deterministic explanation rather than leaving a finding unexplained.

### Dependency risk

A `package.json` or `requirements.txt` can be uploaded on its own at `/dependencies`. The API reads the declared package names and versions, then matches them against a small advisory snapshot bundled with the service. Each match becomes a finding with a severity, the advisory identifier, a plain-English description and the fixed version to move to. Package names are normalised per ecosystem and ranges such as `^4.17.20` or `requests==2.30.0` are reduced to a concrete version before comparison.

The snapshot is deliberately offline: it covers a handful of well-known npm and PyPI advisories so the demo needs no feed or key. It is not a complete vulnerability database, and anything it cannot read is listed as not checked rather than silently passed. Uploading a manifest never installs a package or queries a registry, and the file is capped at `SECURECHECK_MAX_UPLOAD_BYTES`.

## What I left out, and why

Exploitation, fuzzing and credential testing are deliberately absent: the product is a passive configuration read, not an attack tool, and that keeps it safe to run against a client's production site. Continuous monitoring is out of scope for v1; a scan is a point-in-time snapshot. Authenticated scanning is excluded because it needs stored credentials and a much larger threat model.

## Notes for the build

Design direction: trustworthy, not alarmist — a graded score, severity colour used sparingly, plain-language summaries above technical detail.

Tricky parts: verification state must be server-side truth, checks must time out and fail soft, and the mock AI must explain the actual finding rather than emit generic text.

## License

MIT — see the repository `LICENSE`.
