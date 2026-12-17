# Session log

Append-only. One entry per agent session, newest at the bottom. Both roles write here.

**Format**

```markdown
## 31 Oct 2026, 08:12 UTC · builder · run 1928374655
- Batch: 2 items (limit 2)
- P04-1 built, commit a1b2c3d, handed to review
- P04-2 built, commit d4e5f6a, handed to review
- Landed on work. Next unchecked item: P04-3.
```

```markdown
## 31 Oct 2026, 08:52 UTC · reviewer · run 1928374655
- Reviewed: P04-1 approved · P04-2 changes requested (2 follow-ups added)
- Re-ran: npm run lint, npm run typecheck, npm run build
- Landed verdicts on work. Next review: P04-3.
```

Rules: one entry per session, written at the end. Say what actually happened, including a run that did nothing. Never rewrite an older entry.

---

<!-- entries below, newest at the bottom -->

_No sessions logged yet._

- 31 Oct 2026, 19:46 UTC · reviewer · run 41234024072 — review queue empty; nothing to review.

## 31 October 2026, 04:29 UTC · reviewer · run 41166837673
- Review queue empty: no `Review: needed` entries in REVIEW.md — no checks run, no verdicts, nothing landed.

## 31 Oct 2026, 04:27 UTC · builder · run 41166837673
- Batch: 1 item (stopped at 1 — clock; P04-2 not started)
- P04-1 built, commit 3130235, handed to review
- Landed on work (fast-forward to fd0b5e7). Next unchecked item: P04-2.

## 31 October 2026, 19:44 UTC · builder · run 41234024072

## 9 Nov 2026, 14:19 UTC · builder · run 42631910817
- Batch: 1 item
- P04-3 built, commit b957459, handed to review
- Landed on work (fast-forward to dfd3ecf). Next unchecked item: P04-4.
- Batch: 1 item (limit 2; stopped at 1 — P04-3 too large to start with the time left)
- P04-2 built, commit ae7ba8e, handed to review
- Landed on work (fast-forward to 17ed311). Next unchecked item: P04-3.
- Checked: npm run lint, npm run typecheck, npm run build, npm run db:setup; production-server smoke test of the auth gate and department scoping.

## 5 November 2026 · owner · maintenance, no build session
- No build items ran: the model allowance for the runner's default identity has answered 429 "Free usage limit reached" on every scheduled run since 31 Oct. Nothing to review either — REVIEW.md still holds P04-1 and P04-2.
- Cadence cut to two slots a day (05:00, 17:00 UTC) and one build item per batch. A metered allowance is spent per request, and a 20-minute batch that finishes an item costs less than a 45-minute one that half-finishes two.
- Reviewer now runs `always()` and checks out `origin/work`; agent steps are `continue-on-error` with their own timeouts so a dead model call cannot eat the job or skip the landing sweep. A quota probe skips the batch on HTTP 429 instead of retrying for the whole job.
- Skills added under `.opencode/skills/`: `frugal-session`, `token-budget`, and vendored `impeccable` 4.8.0 (pbakaus, Apache-2.0, launcher not bundled) and `frontend-design` (anthropics/skills, Apache-2.0). Builders load one design skill for UI items; reviewers use the critique playbook to report, not redesign.
- Checked whether the free allowance resets: it does not come back. The quota probe now runs anonymously when there is no key and gets 429 in about a second; `Retry-After` resolves to end of the UTC day and is identical for no auth, a bogus token and a junk token, so it is a wall-clock boundary rather than a countdown. The 05:00 UTC slot has been firing five hours after that boundary and still 429s, and the 10:09 UTC run burned a full hour retrying before the job timed out. The quota step therefore probes in both modes and skips the batch on 429.
- Added a free route that needs no card: `google/*` via a Google AI Studio key in `GEMINI_API_KEY`, with `google/gemini-3.5-flash-lite` picked automatically once that secret exists. The probe understands the Gemini free tier (429 means the project's day is spent, resetting at midnight Pacific; 400/403 means the key is wrong) and the workflow stays on the opencode gateway if an OPENCODE_API_KEY appears. Tested the chooser against five secret/input combinations and the probe against four models.
- Still waiting on a working model credential before the next build session. Next unchecked item: P04-3.

## 9 November 2026 · owner · maintenance, no build session
- Seven scheduled runs since 5 Nov all ended success in about 20 seconds and did no work: the logs show `quota probe HTTP 429 (identity: anonymous)`, then the builder and reviewer skip. No commits, no `opencode/*` branches, `work` and `main` both still at df17181.
- The repo still has no secrets, and the scheduled slots are landing 4-7 hours late: 05:00 UTC slots started at 11:33-12:45, 17:00 UTC slots at 20:42-21:58. The 9 Nov 05:00 slot had not started by 13:26 UTC.
- Removed the Google route on the owner's decision. Scheduled runs are opencode-only again: the chooser no longer falls back to a Gemini model, and the probe speaks only to the opencode gateway.
- What unblocks a run, per the OpenCode docs: signed out, the `opencode` provider is not exposed at all, so an anonymous runner can never reach those models. An API key from opencode.ai -> Console -> API keys, added as `OPENCODE_API_KEY`, restores them, and the free `opencode/*-free` models cost nothing per token.
- Review queue is still 2 entries: P04-1 (3130235) and P04-2 (ae7ba8e), both `Review: needed`. Next unchecked item: P04-3.

## 10 November 2026, 01:02 UTC · reviewer · run 42729354012
- Reviewed: P04-3 approved (attempt 1).
- Re-ran: `npm install`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build`; production smoke on :3510 — unauth /leads 307 → /login, owner CRM pages 200, staff CRM pages scoped.
- Cleared a stale P04-2 checkpoint (item already approved, branch gone).
- Landed verdict on work. Review queue empty. Next unchecked item: P04-4.

## 10 November 2026, 13:43 UTC · reviewer · run 42823181119
- Reviewed: none — REVIEW.md has no entry marked `Review: needed` (P04-1, P04-2, P04-3 all approved). Nothing changed.
- Next unchecked item: P04-4.

## 10 November 2026, 22:38 UTC · reviewer · run 42912078601
- Reviewed: none — REVIEW.md has no entry marked `Review: needed` (P04-1, P04-2, P04-3 all approved). No checks run, nothing changed.
- Next unchecked item: P04-4.

## 11 November 2026, 12:55 UTC · reviewer · run 43020806853
- Reviewed: none — REVIEW.md has no entry marked `Review: needed` (P04-1, P04-2, P04-3 all approved). No checks run, nothing changed.
- Next unchecked item: P04-4.

## 11 November 2026, 23:28 UTC · builder · run 43119149482
- Batch: 1 item (limit 1)
- P04-4 built, commit bd3f861, handed to review (cb2a822)
- Added employee directory, attendance check-in/out, leave request/decision, recruitment pipeline; typecheck, lint and build pass
- Landed on work. Next unchecked item: P04-5.

## 12 November 2026, 13:39 UTC · builder · run 43228578675
- Batch: 1 item (limit 1)
- P04-5 built, commit 39f8234, handed to review (f03115f)
- Added projects list, task board with assignee/due dates, notifications feed, and activity log plus notifications on task/project mutations; typecheck, lint, build and prisma validate pass; owner pages smoke-tested on a seeded database
- Landed on work. Next unchecked item: P04-6.

## 12 November 2026, 13:42 UTC · reviewer · run 43228578675
- Reviewed: P04-4 approved (commit bd3f861)
- Re-ran: npm ci, npm run db:setup, npm run lint, npm run typecheck, npm run build — all pass
- Runtime smoke on :3520: owner 200 on all four HR routes; anonymous /leave 307 to login; staff saw only their own leave with the own-records label; staff /recruitment access-denied
- Landed verdict on work. Next review: P04-5.

## 12 November 2026, 22:41 UTC · builder · run 43321608363
- Batch: 1 item (limit 1)
- Split P04-6 into P04-6a-d: dashboard trends, reports + CSV, audit viewer, responsive/README pass
- P04-6a built, commit 6eb5880, handed to review (070851d)
- Added attendance-rate KPI, six-month pipeline-created chart and 14-day attendance-rate chart from department-scoped data; `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck` and `npm run build` pass; no browser runtime smoke
- Landed on work. Next unchecked item: P04-6b.

## 13 November 2026, 12:59 UTC · builder · run 43428980485
- Batch: 1 item (limit 1)
- P04-6b built, commit e387a75, handed to review (2180f28)
- Added `/reports` with server-side `report.view` gate, UTC date ranges, department-scoped pipeline/headcount/attendance/task tables and empty states; `/reports/export` re-checks permission and returns CSV for each report; Reports nav entry enabled
- Ran `npm ci`, `npm run db:generate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; runtime query smoke showed owner and manager totals differ as expected; no browser session smoke
- Landed on work. Next unchecked item: P04-6c.

## 13 November 2026, 13:04 UTC · reviewer · run 43428980485
- Batch: 3 reviews (P04-5, P04-6a, P04-6b)
- Reviewed: P04-5 approved, P04-6a approved, P04-6b approved
- Re-ran in projects/04-nexus-business-suite: npm ci, npm run db:setup, npm run lint, npm run typecheck, npm run build — all pass
- Runtime smoke on :3520 (signed cookies): staff and manager task scoping held with no cross-department leak; owner and staff dashboards 200; reports 200 for owner/manager, access-denied for staff, CSV export 200/403/401/400 as expected, owner vs manager CSV totals differed
- Landed all three verdicts on work. Review queue empty. Next review: none (next TODO: P04-6c).

## 13 November 2026, 13:20 UTC · reviewer · run 43518981742
- Batch: 0 reviews — review queue empty; nothing to review.
- No `Review: needed` entry in `REVIEW.md`; no open builder branches on origin.
- Left the checkpoint (idle) untouched. Next review: none (next TODO: P04-6c).

## 14 November 2026, 12:03 UTC · builder · run 43592444701
- Batch: 1 item (limit 1)
- P04-6c built, commit 8d20ac7, handed to review (40f8088)
- Added `/activity` audit viewer with a server-side `activity.read` gate, summary/entity/action/actor/date filters, 25-row pagination, empty and access-denied states; Activity log nav item enabled
- Ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; seeded Prisma query returned 80 rows, 7 actions, 18 actors and a 25-row first page; no browser session smoke
- Landed on work. Next unchecked item: P04-6d.

## 14 November 2026, 12:08 UTC · reviewer · run 43592444701
- Reviewed: P04-6c approved (1 entry)
- Re-ran: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass
- Runtime smoke on `npm run start` (:3521): owner `/activity` 200 (80 entries), staff access-denied, unauthenticated 307 to `/login`, unmatched filter empty state
- Landed verdict on work. Next review: none (next TODO: P04-6d).

## 14 November 2026, 21:34 UTC · reviewer · run 43641261983
- Batch: 0 reviews — review queue empty; nothing to review.
- No `Review: needed` entry in the `REVIEW.md` queue; left the checkpoint (idle) untouched. Next review: none (next TODO: P04-6d).

## 15 November 2026, 12:35 UTC · builder · run 43714384246
- Batch: 1 item (P04-6d).
- P04-6d: skip link and focusable main region, mobile drawer close/Escape/`aria-expanded` with closed drawer out of the tab order, captions on every data table, Nexus README case study and Shipped status; commit `a8cbb05`, handed to review.
- Ran `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser session smoke.
- Landed on work. Next unchecked item: P01-1.

## 15 November 2026, 12:37 UTC · reviewer · run 43714384246
- Reviewed: P04-6d approved (1 entry); added follow-up `P04-6d-r1` for drawer focus management.
- Re-ran: `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass.
- Checked skip link/main target, drawer close/Escape/overlay/link dismissal, `aria-expanded`, `invisible` vs `lg:visible`, captions and scoped headers on all 8 tables, README seed/states/dark-mode claims, root Shipped row.
- Landed verdict on work. Next review: none (next TODO: P01-1).

## 15 Nov 2026, 21:33 UTC · builder · run 43763954008
- Batch: 1 item (limit 1)
- P04-6d-r1 built, commit 17566f8, handed to review
- Landed on work. Next unchecked item: P01-1.

## 15 Nov 2026, 21:36 UTC · reviewer · run 43763954008
- Reviewed: P04-6d-r1 approved (1 entry)
- Re-ran: `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass
- Verified drawer focus move/trap/restore and the inert background by reading the diff; no browser smoke available for client focus
- Landed verdict on work. Next review: none (next TODO: P01-1).

## 16 November 2026, 13:50 UTC · reviewer · run 43875420235
- Batch: 0 reviews — review queue empty; nothing to review.
- No `Review: needed` entry in the `REVIEW.md` queue; left the checkpoint (idle) untouched. Next review: none (next TODO: P01-1).

## 17 November 2026, 01:06 UTC · reviewer · run 43989567552
- Batch: 0 reviews — review queue empty; nothing to review.
- No `Review: needed` entry in the `REVIEW.md` queue (only explanatory references to the marker); left the checkpoint (idle) untouched. Next review: none (next TODO: P01-1).

## 17 November 2026, 14:19 UTC · builder · run 44100144977
- Batch: 1 item
- P01-1 built, commit 7574b4a, handed to review
- Checks: `npm install`, `prisma migrate dev`, seed, `npm run lint`, `npm run typecheck`, `npm run build`, production smoke of `/`, `/collections`, `/collections/atelier-noir` and `/cart`
- Landed on work. Next unchecked item: P01-2.

## 17 November 2026, 23:53 UTC · builder · run 44202222456
- Batch: 1 item
- P01-2 built, commit 240a790, handed to review
- Checks: `npm install`, `prisma migrate dev --name home_content`, seed, `npm run lint`, `npm run typecheck`, `npm run build`, production smoke of the home page
- Landed on work. Next unchecked item: P01-3.

## 17 November 2026, 23:59 UTC · reviewer · run 44202222456
- Reviewed: P01-1 approved · P01-2 approved (2 entries; follow-up `P01-1-r1` added for the unknown-slug 200)
- Re-ran: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass
- Runtime smoke on `:3600`: home, collections, both seeded collections and the bag return 200 with seeded content; unknown collection slug renders the not-found body but still returns 200
- Cosmetic doc fix during review: project README seed-determinism sentence now notes order dates are relative to the seed day
- Landed verdicts on work. Next review: none (next TODO: P01-3).

## 18 November 2026, 13:54 UTC · builder · run 44316251094
- Batch: 1 item
- P01-3 built, commit ab486ce, handed to review
- Added URL-driven sort/filter on collection pages and a new `/products` catalogue; product pages with gallery, variant stock picker, size guide and related pieces
- Checks: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build`, production smoke of `/products`, a filtered catalogue, a product page and a filtered collection — all pass
- Known: unknown product slugs render the not-found body with HTTP 200, same streaming limit as `P01-1-r1`
- Landed on work. Next unchecked item: P01-4.

## 18 November 2026, 14:07 UTC · reviewer · run 44316251094
- Reviewed: P01-3 approved (1 entry; follow-ups `P01-3-r1` product-slug 404 and `P01-3-r2` availability/size semantics)
- Re-ran: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass
- Runtime smoke on `:3210`: `/products` 24 cards, `?size=M` 13, `?size=S` 11, `?availability=sold-out` 0 with empty state, `?price=over-250&sort=price-asc` 5, product page 200 with 4 related, filtered collection 3; unknown product slug renders not-found body but returns 200 (tracked)
- SQLite check: 99 variants, 5 zero-stock, no fully sold-out product in seed
- Landed verdict on work. Next review: none (next TODO: P01-4).

## 18 Nov 2026, 23:27 UTC · builder · run 44419448086
- Batch: 1 item (P01-4 split into P01-4a bag / P01-4b checkout before starting)
- P01-4a built, commit 75b799b, handed to review
- Re-ran: npm run lint, npm run typecheck, npm run build, npm run db:setup; production smoke test of /cart empty and populated (200, correct totals)
- Landed on work. Next unchecked item: P01-4b (after P01-4a review).

## 18 Nov 2026, 23:30 UTC · reviewer · run 44419448086
- Reviewed: P01-4a approved (1 entry; no follow-ups needed)
- Re-ran: `npm ci`, `npx prisma validate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass
- Functional smoke on `:3456` with SQLite fixtures: `/`, product page, `/cart` empty all 200; seeded cart shows "2 pieces", `$840` subtotal, header "Bag, 2 items"; no-JS update form 2→5, 100→10 line cap, 9→2 stock clamp, foreign cookie no-op, remove deletes
- Non-blocking: "added" message when stock-clamped down; empty `Cart` row lingers after last removal
- Landed verdict on work. Next review: none (next TODO: P01-4b).

## 19 Nov 2026, 14:24 UTC · builder · run 44540861095
- Batch: 1 item (limit 1)
- P01-4b built, commit `9018ca0`, handed to review (checkout, mock payment, discount validation, atomic order write, confirmation)
- Re-ran: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; checked transaction support and rollback with a throwaway script
- Landed on work at `99bfd3f` (fast-forward). Next unchecked item: P01-5.

## 19 Nov 2026, 14:45 UTC · reviewer · run 44540861095
- Reviewed: P01-4b approved (1 entry; 1 follow-up added: P01-4b-r1)
- Re-ran: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; build emits `/checkout` and `/checkout/[orderNumber]`
- Logic checked directly: discount thresholds (WELCOME10 9,999 reject / 10,000→1,000 off; ATELIER25 24,999 reject / 25,000→2,500 off), unknown code, expired/bad card, bad email, shipping 850→0 at 15,000
- Smoke on `:3488`: `/`, empty `/checkout` 200; seeded cart renders summary + demo codes + Place order; `/checkout/MS-1001` renders confirmation with totals and address
- Non-blocking: public confirmation page with guessable order number (gate in P01-5 or use a token); discount input text lingers after Remove code
- Landed verdict on work. Next review: none (next TODO: P01-5).

## 19 Nov 2026, 23:51 UTC · reviewer · run 44637599001
- Reviewed: nothing — review queue has no `Review: needed` entries (newest is P01-4b, already approved)
- No checks run, no verdicts, nothing to land. Next review: none (next TODO: P01-5).

## 20 Nov 2026, 13:56 UTC · builder · run 44748098599
- Batch: 1 item; P01-5 split into P01-5a to P01-5d first
- P01-5a built, commit 77efdd8, handed to review
- Checks in `projects/01-maison-store`: `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; seeded demo password hash verified
- Landed on work. Next unchecked item: P01-5b.

## 20 Nov 2026, 14:05 UTC · reviewer · run 44748098599
- Reviewed: P01-5a changes requested (2 follow-ups added: P01-5a-r1, P01-5a-r2)
- Findings: guest-checkout customers with a null password hash cannot register; published fallback session secret allows cookie forgery when `AUTH_SECRET` is unset
- Re-ran in `projects/01-maison-store`: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass
- Landed verdict on work. Next review: none (P01-5a back with the builder).

## 20 Nov 2026, 23:00 UTC · builder · run 44833258838
- Batch: 1 item — P01-5a redo, also closing follow-ups P01-5a-r1 and P01-5a-r2
- P01-5a fixed, commit a8b9d2b, handed to review (round 2); r1 and r2 marked done
- Fixed: guest-checkout rows claimed on registration; random per-process session secret when `AUTH_SECRET` is unset; sign-in password capped at 128 characters
- Checks in `projects/01-maison-store`: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser session smoke run
- Landed on work. Next unchecked item: P01-5b.

## 20 Nov 2026, 23:05 UTC · reviewer · run 44833258838
- Reviewed: P01-5a round 2 approved · P01-5a-r1 approved · P01-5a-r2 approved (commit a8b9d2b)
- Re-ran: npm ci, npm run db:setup, npm run lint, npm run typecheck, npm run build — all pass
- Checked guest-claim registration path and per-process session secret; no findings
- Landed verdicts on work. Next review: queue empty.

## 21 Nov 2026, 13:22 UTC · builder · run 44907997400
- Batch: 1 item — P01-5b
- P01-5b built, commit dd774ac, handed to review
- Added recent orders to the account home, `/account/orders`, and `/account/orders/[orderNumber]` scoped to the signed-in customer; per-item status and a derived tracking timeline; `OrderItem.status` migration and seed
- Checks in `projects/01-maison-store`: `npx prisma validate`, `npx prisma generate`, `npm run lint`, `npm run typecheck`, `npm run build`, `prisma db push`, `npm run db:seed` — all pass; verified Ada's orders and item statuses in SQLite, no browser click-through
- Landed on work. Next unchecked item: P01-5c.

## 21 Nov 2026, 13:24 UTC · reviewer · run 44907997400
- Reviewed: P01-5b round 1 approved (commit dd774ac)
- Re-ran in `projects/01-maison-store`: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass
- Checked customer-scoped order queries, empty/not-found states, timeline for delivered/in-transit/cancelled, seed and README claim; no findings
- Landed verdict on work. Review queue empty.

## 22 Nov 2026, 13:12 UTC · builder · run 45025804538
- Batch: 1 item — P01-5c
- P01-5c built, commit a79dcb9, handed to review
- Added `/account/addresses` list with empty state, add/edit forms, delete and set-default actions; server-side validation and customer-scoped writes; one default address kept across changes; account-home link and README update
- Checks in `projects/01-maison-store`: `npm install`, `npx prisma generate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser click-through
- Landed on work. Next unchecked item: P01-5d.

## 22 Nov 2026, 13:18 UTC · reviewer · run 45025804538
- Reviewed: P01-5c round 1 approved (commit a79dcb9)
- Re-ran in `projects/01-maison-store`: `npm install`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass
- Checked customer-scoped address reads/writes, server-side validation, one-default invariant across create/edit/delete, empty/loading/error states, seed and README claims; no findings
- Runtime smoke: unauthenticated `/account/addresses` redirects to `/account/sign-in`
- Landed verdict on work. Review queue empty. Next unchecked item: P01-5d.

## 22 Nov 2026, 22:21 UTC · reviewer · run 45077164994
- Batch: 0 reviews — review queue empty; nothing to review.
- No `Review: needed` entry in the `REVIEW.md` queue (only the two explanatory references to the marker); left the checkpoint (idle) untouched. Next review: none (next TODO: P01-5d).

## 23 Nov 2026, 15:48 UTC · builder · run 45208503934
- Batch: 1 item (limit 1)
- P01-5d built, commit e6b3329, handed to review (commit 370269a)
- Added customer-scoped wishlist server actions, a save control on the product page with a guest sign-in prompt, a `/wishlist` page with empty and guest states, and header/account links; README updated
- Checks in `projects/01-maison-store`: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `DATABASE_URL=file:./prisma/dev.db npm run build` — all pass; no browser click-through
- Landed on work. Next unchecked item: P01-6.

## 24 Nov 2026, 03:21 UTC · builder · run 45317647054
- Batch: 1 item (limit 1)
- P01-6 split into P01-6a..e; P01-6a built, commit 2951327, handed to review (commit 438801b)
- Added storefront SEO metadata, Open Graph and JSON-LD, plus noindex on private routes
- Checks in `projects/01-maison-store`: `npm ci`, `npm run db:generate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; production smoke confirmed canonical links, JSON-LD types and the cart noindex tag
- Landed on work. Next unchecked item: P01-6b.

## 24 Nov 2026, 03:55 UTC · reviewer · run 45317647054
- Batch: 2 reviews (limit 3)
- Reviewed: P01-5d approved (commit e6b3329) · P01-6a approved (commit 2951327)
- Re-ran in `projects/01-maison-store`: `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `DATABASE_URL=file:./prisma/dev.db npm run build` — all pass; production smoke on :3541 confirmed wishlist scoping plus Product/CollectionPage/Breadcrumb/Organization/WebSite JSON-LD, canonical tags and `noindex, nofollow` on cart and wishlist
- Landed verdicts on work. Review queue empty. Next build item: P01-6b.

## 24 Nov 2026, 15:42 UTC · builder · run 45427316337
- Batch: 1 item (limit 1)
- P01-6b built, commit 4df8fd7, handed to review (commit 62bf468)
- Added a shared `ProductMedia` component: `next/image` with responsive sizes and priority when a photo URL exists, accessible gradient placeholders otherwise; wired into product cards, the product gallery, home featured/collection panels and the collections index
- Checks in `projects/01-maison-store`: `npm ci`, `npm run db:generate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. No browser click-through was run.
- Landed on work. Next unchecked item: P01-6c.

## 24 Nov 2026, 15:48 UTC · reviewer · run 45427316337
- Batch: 1 review (limit 3)
- Reviewed: P01-6b approved (commit 4df8fd7)
- Re-ran in `projects/01-maison-store`: `npm ci`, `DATABASE_URL=file:./prisma/dev.db npm run db:setup`, `npm run lint`, `npm run typecheck`, `DATABASE_URL=file:./prisma/dev.db npm run build` — all pass. No browser click-through.
- Checks: `ProductMedia` fills a positioned parent in both branches; placeholder carries `role="img"` + descriptive label; gallery main image uses priority and responsive sizes; gallery query selects `url`. Seeded image URLs are null by design, and local `public/` paths are the documented photo route (no remote hosts configured).
- Landed verdict on work. Review queue empty. Next build item: P01-6c.

## 25 Nov 2026, 01:18 UTC · builder · run 45524500006
- Batch: 1 item (limit 1)
- P01-6c built and handed to review, commit 826f326 (handoff 91d9a7b)
- Added route loading skeletons for products, product detail, collections, collection detail, account and checkout; account and checkout error boundaries; order-specific not-found pages for account order detail and checkout confirmation
- Re-ran in `projects/01-maison-store`: `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. No browser click-through.
- Landed on work. Next unchecked item: P01-6d.

## 25 Nov 2026, 01:25 UTC · reviewer · run 45524500006
- Batch: 1 review (limit 3)
- Reviewed: P01-6c approved (commit 826f326)
- Re-ran in `projects/01-maison-store`: `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `DATABASE_URL=file:./prisma/dev.db npm run build` — all pass.
- Checks: six route loading skeletons with `aria-busy` + `sr-only` status, account/checkout client error boundaries with reset, and order-specific `noindex` not-found pages; both order pages still call `notFound()`. Smoke on `:3566`: `/checkout/MS-9999` rendered the new not-found body (HTTP 200 — the pre-existing streaming limitation tracked in P01-4b-r1) and `/products` returned 200.
- Landed verdict on work. Review queue empty. Next build item: P01-6d.

## 25 Nov 2026, 15:32 UTC · builder · run 45644058948
- Batch: 1 item (limit 1)
- P01-6d built and handed to review, commit 8a1ddc8 (handoff 587e0d2)
- Accessibility pass: darkened the subtle-text token and added a control-border token for contrast, added an invalid-field border, returned focus to the header menu triggers on Escape, set the sticky-header anchor offset, extended reduced-motion to animations, and labelled product-card colours for screen readers
- Re-ran in `projects/01-maison-store`: `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. No browser click-through or automated axe run.
- Landed on work. Next unchecked item: P01-6e.

## 26 Nov 2026, 00:56 UTC · builder · run 45731689633
- Batch: 1 item (limit 1)
- P01-6e built and handed to review, commit ec833bf (handoff a56dca9)
- Added real home, catalogue and product screenshots to `public/screenshots/` and a Screenshots section to the project README; aligned the definition-of-done setup step with `npm run db:setup` / `npm run dev` and re-checked the demo account, discount codes and order states against `prisma/seed.ts`
- Ran in `projects/01-maison-store`: `npm install`, `cp .env.example .env`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; `npm start` smoke on `/`, `/products`, `/products/wool-overcoat` all 200 before capturing the screenshots
- Landed on work. Next unchecked item: P01-1-r1.

## 26 Nov 2026, 01:00 UTC · reviewer · run 45731689633
- Batch: 2 reviews (limit 3)
- Reviewed: P01-6d approved (commit 8a1ddc8) · P01-6e approved (commit ec833bf)
- Re-ran in `projects/01-maison-store`: `npm ci`, `cp .env.example .env`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `DATABASE_URL=file:./prisma/dev.db npm run build` — all pass.
- P01-6d: computed contrast (ink-subtle 5.35:1 paper, line-control 3.17:1 paper / 3.47:1 surface), confirmed form labels + `aria-invalid` borders, Escape focus return for both header menus, skip link and landmarks, reduced-motion. No findings.
- P01-6e: verified three real 1440×900 PNG captures (home, catalogue, product) against their captions, README voice clean, setup line matches the shipped scripts, demo account/discounts/orders match `prisma/seed.ts`. No findings.
- Landed both verdicts on work. Next review: none pending.

## 26 Nov 2026, 15:13 UTC · reviewer · run 45842544543
- Batch: 0 reviews — REVIEW.md has no entry marked `Review: needed`; every entry is approved or changes requested and the last verdicts (P01-6d, P01-6e) already landed on work in f8d9ce5.
- Cleared the stale `reviewing` checkpoint left by run 45731689633 (its branch is gone and its verdicts are landed) and set the checkpoint to idle.
- Ran no project checks because nothing was reviewed.

## 27 Nov 2026, 01:23 UTC · reviewer · run 45919746593
- Batch: 0 reviews — REVIEW.md has no entry marked `Review: needed`; the newest verdicts (P01-6d, P01-6e) already landed in f8d9ce5 and no new build has been handed over.
- Ran no project checks because nothing was reviewed. Next unchecked builder item: P01-1-r1.

## 27 Nov 2026, 15:11 UTC · reviewer · run 46018773454
- Batch: 0 reviews — REVIEW.md has no entry marked `Review: needed`; every entry is approved or changes requested and no new build has been handed over since the last verdicts landed.
- Ran no project checks because nothing was reviewed. Next unchecked builder item: P01-1-r1.

## 28 Nov 2026, 00:26 UTC · builder · run 46087559950
- Batch: 1 item (P01-1-r1)
- P01-1-r1 built, commit 97c362c, handed to review: a Node-runtime proxy checks the collection slug and rewrites unknown slugs to the not-found route for a real 404.
- Ran npm ci, npm run db:setup, npm run lint, npm run typecheck, npm run build; production smoke on npm run start — /collections/does-not-exist → 404, valid collections and filters → 200.
- Landed on work. Next unchecked item: P01-3-r1.

## 28 Nov 2026, 00:30 UTC · reviewer · run 46087559950
- Batch: 1 review (P01-1-r1)
- P01-1-r1 approved: Node-runtime `src/proxy.ts` returns a real 404 for unknown collection slugs while valid slugs and filters stay 200.
- Re-ran: npm ci, npm run db:setup, npm run lint, npm run typecheck, npm run build; production smoke on :3577 — /collections/does-not-exist 404, /collections/atelier-noir (and filtered) 200.
- Landed verdict on work. Next review: queue empty; next unchecked builder item P01-3-r1.

## 28 Nov 2026, 14:22 UTC · reviewer · run 46152123973
- Batch: 0 reviews — review queue empty; no entry marked "Review: needed".
- Changed nothing except this log line. Next unchecked builder item: P01-3-r1.

## 28 Nov 2026, 22:44 UTC · builder · run 46197881149
- Batch: 1 item (P01-3-r1)
- P01-3-r1 built, commit d870f82, handed to review: extended `src/proxy.ts` to resolve `/products/<slug>` and return a real 404 for an unknown product, matching the collection handling from P01-1-r1.
- Ran npm ci, npm run db:setup, npm run lint, npm run typecheck, npm run build; production smoke on :3411 — /products/does-not-exist → 404, /products and /products/wool-overcoat (with and without query) → 200.
- Landed on work. Next unchecked item: P01-3-r2.

## 28 Nov 2026, 22:55 UTC · reviewer · run 46197881149
- Batch: 1 entry (P01-3-r1), limit 3; only real "Review: needed" entry in the queue (line 21 is the fenced template example)
- Reviewed: P01-3-r1 approved — real 404 for unknown `/products/<slug>`; no follow-ups needed
- Re-ran: npm ci, npm run db:setup, npm run lint, npm run typecheck, npm run build (all pass); production smoke on :3577 — /products, /products/wool-overcoat, /products/wool-overcoat?size=M, /collections/atelier-noir → 200; /products/does-not-exist, /products/does-not-exist?x=1, /collections/does-not-exist → 404 with "Page not found"; / → 200
- Landed verdict on work. Next review: queue empty.

## 29 Nov 2026, 14:01 UTC · builder · run 46270278129
- Batch: 1 item (P01-3-r2)
- P01-3-r2 built, commit bbbceb1, handed to review: decided All pieces includes sold-out matches under a size/colour filter; `whereForFilters` now requires `stock > 0` only for In stock, and the README documents it.
- Ran npm ci, npm run db:generate, npm run lint, npm run typecheck, npm run build (all pass); seeded SQLite count shows size S moves from 11 to 13 products.
- Landed on work (fast-forward to 8fc15b3). Next unchecked item: P01-4b-r1.

## 29 Nov 2026, 23:05 UTC · reviewer · run 46320832361
- Batch: 1 entry (P01-3-r2), limit 3; the only real "Review: needed" entry (line 21 is the fenced template example)
- Reviewed: P01-3-r2 approved — All pieces now includes sold-out matches under a size/colour filter; In stock still requires stock; README matches
- Re-ran: npm ci, npm run db:setup (4 collections / 24 products / 99 variants / 8 orders), npm run lint, npm run typecheck, npm run build (all pass)
- Verified count directly in prisma/dev.db: 13 products with size S, 11 with size S in stock, 2 sold-out-only — matches the claimed 11→13
- Landed verdict on work. Next review: queue empty.

## 30 Nov 2026, 16:44 UTC · builder · run 46464224877
- Batch: 1 item (P01-4b-r1)
- P01-4b-r1 built, commit f9017e8, handed to review: extended `src/proxy.ts` so an unknown `/checkout/<orderNumber>` resolves against the order table and rewrites to `/_not-found`, matching the collection and product fixes.
- Ran npm ci, npm run db:setup, npm run lint, npm run typecheck, npm run build (all pass); production smoke on :3411 — `/checkout/MS-1001` 200, `/checkout/MS-9999` 404, `/checkout` 200.
- Landed on work (fast-forward to c4c3f40). Next unchecked item: P07-1; P01-4b-r1 awaits review.

## 30 Nov 2026, 16:45 UTC · reviewer · run 46464224877
- Batch: 1 entry (P01-4b-r1), limit 3; queue otherwise empty
- Reviewed: P01-4b-r1 approved — unknown `/checkout/<orderNumber>` now returns a real 404; known order and bare `/checkout` unchanged
- Re-ran: npm ci, npm run db:setup (4 collections / 24 products / 99 variants / 8 orders), npm run lint, npm run typecheck, npm run build (all pass); production smoke on :3411 — `/checkout` 200, `/checkout/MS-1001` 200, `/checkout/MS-9999` 404
- Landed verdict on work. Next review: queue empty.

## 1 December 2026, 07:39 UTC · builder · run 46599220359
- Batch: 1 item (P07-1)
- P07-1 built, commit 56e7627, handed to review: FastAPI `api/` with typed pydantic-settings and `/health`, Next.js `web/` reading-first shell with live API status, `Makefile`, `.env.example`, ruff config; project README setup notes and root status row updated to In progress.
- Ran `ruff check .` (api), `/health` via FastAPI TestClient (200, status ok, mock mode), `npm run lint`, `npm run typecheck`, `npm run build` (web) — all pass. `pytest` deferred to P07-6; no tests exist yet.
- Landed on work (fast-forward to 9a528c0). Next unchecked item: P07-2; P07-1 awaits review.

## 1 December 2026, 08:00 UTC · reviewer · run 46599220359
- Batch: 1 entry (P07-1), limit 3; queue otherwise empty
- Reviewed: P07-1 approved — FastAPI scaffold with typed settings and `/health`, Next.js reading-first shell with three-state API status chip, `Makefile`, `.env.example`; README claims match the code
- Re-ran: api `ruff check .` (pass), `GET /health` via FastAPI TestClient (200, status ok, mock mode); web `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=... npm run build` (all pass). `pytest` deferred to P07-6 as documented; no tests exist yet.
- Landed verdict on work. Next review: queue empty.

## 2 December 2026, 14:50 UTC · reviewer · run 46901308024
- Review queue empty: no `Review: needed` entries in REVIEW.md (line 21 is the fenced template example) — no checks run, no verdicts, nothing landed.

## 3 December 2026, 18:43 UTC · reviewer · run 47176214090
- Review queue empty: no `Review: needed` entries in REVIEW.md (line 21 is the fenced template example) — no checks run, no verdicts, nothing landed.

## 4 Dec 2026, 14:10 UTC · builder · run 47349112697
- Batch: 1 item (limit 1)
- P07-2 built, commit 0e31cc2, handed to review
- Landed on work. Next unchecked item: P07-3.

## 4 Dec 2026, 14:20 UTC · reviewer · run 47349112697
- Reviewed: P07-2 approved (0 findings; two non-blocking notes)
- Re-ran: `ruff check .`, `pytest -q` (5 passed), and an independent FastAPI `TestClient` smoke (seed 3, upload 201, 415/422 rejections, reindex 200, delete 204, 404s, health 200) in a clean venv
- Landed verdict on work. Next review: queue empty.

## 5 December 2026, 00:08 UTC · reviewer · run 47448509171
- Review queue empty: no `Review: needed` entries in REVIEW.md (line 21 is the fenced template example) — no checks run, no verdicts, nothing landed.

## 5 December 2026, 14:32 UTC · reviewer · run 47528348620
- Review queue empty: no `Review: needed` entries in REVIEW.md (line 21 is the fenced template example) — no checks run, no verdicts, nothing landed.

## 5 December 2026, 23:06 UTC · builder · run 47579647421
- Batch: 1 item (limit 1)
- P07-3 built, commit `dc2e119`, handed to review (`009bbe4` on work)
- Verified in `projects/07-documind/web`: `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass
- Landed on work. Next unchecked item: P07-4.

## 5 Dec 2026, 23:10 UTC · reviewer · run 47579647421
- Reviewed: P07-3 approved (0 findings)
- Re-ran: `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/07-documind/web` — all pass; build emits `/workspace`
- Checked workspace loading/empty/error/offline states, upload progress, delete confirmation, re-index, and client types against the P07-2 API contract
- Landed verdict on work. Next review: queue empty.

## 6 December 2026, 14:24 UTC · builder · run 47659520400
- Batch: 1 item (limit 1)
- P07-4 built, commit `b9fdfb9`, handed to review (`a8c6014` on work, merged)
- Added cosine retrieval, mock/OpenAI provider interface, conversation history, and an `/ask` surface with inline citations and a source panel
- Verified in `projects/07-documind`: `ruff check .`, `pytest -q` (7 passed), `npm run lint`, `npm run typecheck`, `npm run build` — all pass
- Landed on work. Next unchecked item: P07-5.

## 6 December 2026, 14:52 UTC · reviewer · run 47659520400
- Reviewed: P07-4 approved (0 blocking findings)
- Re-ran in `projects/07-documind/api`: `ruff check .`, `pytest -q` (7 passed); in `web/`: `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` — all pass, build emits `/ask`
- Independent TestClient smoke: seed 3 docs, ask 201 with citations, follow-up appends (4 messages), list/get 200, unknown 404, blank question 422, delete 204 then 404
- Landed verdict on work. Next review: queue empty.

## 6 December 2026, 23:11 UTC · builder · run 47714083570
- Batch: 1 item (limit 1)
- P07-5 built, commit `4f90bb6`, handed to review (`8ac13d4` on work, merged)
- Added deterministic study tools: summary, key points, Markdown notes, flashcards, persisted study sets, get/generate/export endpoints, and a `/study` surface with document picker, reveal-on-click cards, regenerate, export and empty/loading/error states
- Verified in `projects/07-documind`: `ruff check .`, `pytest -q` (11 passed), `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` (emits `/study`); TestClient smoke for upload/generate/export/404
- Landed on work. Next unchecked item: P07-6.

## 6 December 2026, 23:17 UTC · reviewer · run 47714083570
- Reviewed: P07-5 approved (0 blocking findings)
- Re-ran in `projects/07-documind/api`: `ruff check .`, `pytest -q` (11 passed); in `web/`: `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` — all pass, build emits `/study`
- Independent TestClient smoke: get-before-generation 404, generate 200 with summary/key points/notes/flashcards, export 200 `text/markdown` with attachment filename, unknown document 404 on get/generate/export; demo seed generates for all 3 sample documents
- Non-blocking: export omits the notes/outline section shown on `/study`; corrected the README overclaim and tracked the fix as P07-5-r1
- Landed verdict on work. Next review: queue empty.

## 7 December 2026, 16:47 UTC · builder · run 47869795266
- Batch: 1 item (P07-5-r1, redo of P07-5)
- P07-5-r1 built, commit 0268940, handed to review: export now includes the notes/outline
- Verified in `projects/07-documind/api`: `ruff check .` (all passed), `pytest -q` (11 passed); no web changes
- Landed on work. Next unchecked item: P07-6.

## 7 December 2026, 17:05 UTC · reviewer · run 47869795266
- Reviewed: P07-5-r1 approved
- Re-ran in `projects/07-documind/api` from a clean venv: `ruff check .` (all passed), `pytest -q` (11 passed)
- Checked export content/order against `/study`; cosmetic fix: moved notes ahead of flashcards in the export so order matches the page (tests re-run, 11 passed)
- Landed verdict on work. Next review: queue empty.

## 8 December 2026, 05:42 UTC · builder · run 47995163413
- Batch: 1 item (limit 1)
- P07-6 built, commit de5bde9, handed to review: end-to-end endpoint pytest suite, retrieval evaluation fixture set, API Dockerfile with .dockerignore, README architecture diagram and Docker/test setup
- Verified in `projects/07-documind/api`: `ruff check .` clean, `pytest -q` 30 passed; `docker build` succeeded and a `/health` smoke request returned ok
- Screenshots remain the existing per-surface flow descriptions; no browser capture available in this environment
- Landed on work. Next unchecked item: P09-1.

## 8 December 2026, 05:47 UTC · reviewer · run 47995163413
- Reviewed: P07-6 approved
- Re-ran in `projects/07-documind/api` from a clean venv: `pip install -r requirements-dev.txt`, `ruff check .` (all passed), `pytest -q` (30 passed, benign Starlette deprecation warnings)
- `docker build` succeeded; `docker run` served `/health` 200 and `docker exec id -un` returned `documind` (non-root)
- Verdicts landed on work. Next review: queue empty.

## 9 December 2026, 02:26 UTC · builder · run 48211994740
- Batch: 1 item (limit 1)
- P09-1 scaffolded SecureCheck: FastAPI shell (settings, SQLite schema, health endpoint, pytest smoke tests), Next.js shell (tokens, home page, API status), `.env.example`, Makefile, acceptable-use README; commit d45d67c
- Verified in `projects/09-securecheck`: `ruff check .` clean, `pytest -q` 2 passed in `api/`; `npm run lint`, `npm run typecheck`, `npm run build` pass in `web/` (no browser session smoke)
- Handed to review: P09-1 round 1. Landed on work as 53e9a97. Next unchecked item: P09-2.

## 9 December 2026, 18:53 UTC · builder · run 48377288692
- Batch: 1 item (limit 1)
- P09-2 built, commit 8f5e63f, handed to review: target create/list/detail, DNS TXT and served-file challenges, pending/failed/verified state machine with attempt count, scan endpoints returning 403 until verified, demo seed, and the `/targets` web onboarding surface
- Verified in `projects/09-securecheck`: `ruff check .` clean, `pytest -q` 8 passed in `api/`; `npm run lint`, `npm run typecheck`, `npm run build` pass in `web/` (no live browser or real DNS lookup; the mock provider was exercised through the TestClient)
- Landed on work as 2d36e47. Next unchecked item: P09-3.

## 10 December 2026, 21:05 UTC · reviewer · run 48642254703
- Reviewed: P09-1 approved · P09-2 approved
- Re-ran in `projects/09-securecheck` from a fresh venv: `pip install -r api/requirements-dev.txt`, `ruff check .` (all passed), `pytest -q` (8 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` in `web/` (routes `/`, `/_not-found`, `/targets`)
- Independent seed smoke: 4 demo targets (3 verified, 1 pending); pending scan 403, verified scan 201
- Verdicts landed on work. Next review: queue empty.

## 11 December 2026, 21:53 UTC · builder · run 48882280374
- Batch: 1 item (limit 1)
- P09-3 built, commit 50458b0, handed to review: passive check engine (DNS, TLS, six graded security headers, cookie flags, public configuration), findings with severity/evidence/remediation, deterministic offline mock plus opt-in real read-only mode, `GET /scans/{id}`, seeded completed scans, and the `/scans/[id]` report page
- Verified in `projects/09-securecheck`: `ruff check .` clean, `pytest -q` 12 passed in `api/`; `npm run lint`, `npm run typecheck`, `npm run build` pass in `web/` (build emits `/scans/[id]`; no live network lookup, real mode not exercised)
- Landed on work as 2a17d26. Next unchecked item: P09-4.

## 11 December 2026, 22:02 UTC · reviewer · run 48882280374
- Reviewed: P09-3 (round 1) — changes requested
- Re-ran in `projects/09-securecheck`: `ruff check .` (all passed), `pytest -q` (12 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` (build emits `/scans/[id]`)
- Independent TestClient smoke on a throwaway seeded DB: 3 verified targets' scans grade B/D/C with 1/8/3 findings; pending target scan 403; unknown scan 404
- Findings: opt-in real scan does not re-check the resolved address is public (SSRF when verification stays mock); real-mode TLS protocol check can't detect legacy TLS and mislabels unreachable endpoints; real-mode cookie check emits false findings when no cookies are set; `/scans/[id]` renders a failed scan as "no issues". Follow-ups P09-3-r1…r4 added to TODO.
- Default mock demo path is correct and all checks pass; only the real provider and failed-scan state block approval.

## 12 December 2026, 20:38 UTC · builder · run 49022409819
- Batch: 1 item (1 redo)
- P09-3 round 2 rebuilt, commit bd3ce64, handed to review: real scan mode reuses the public-address guard, TLS probes 1.0–1.3 and reports an unreachable endpoint as its own result, a no-cookie response passes the cookie check, and `/scans/[id]` shows a failed scan's stored error. Follow-ups P09-3-r1…r4 fixed in the same commit and marked for review.
- Verified in `projects/09-securecheck`: `ruff check .` clean, `pytest -q` 15 passed in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` pass in `web/`. Real-mode private-address refusal tested with a monkeypatched resolver; no live network lookup.
- Landed on work as 224b9b6. Next unchecked item: P09-4.

## 13 December 2026, 19:53 UTC · builder · run 49155158144
- Batch: 1 item
- P09-4 built, commit 63d3b17, handed to review: dependency risk parses `package.json`/`requirements.txt`, matches a bundled npm/PyPI advisory snapshot and returns findings with severity and fixed versions; `/dependencies` upload surface with loading, empty and error states; seeded sample manifest.
- Verified in `projects/09-securecheck`: `ruff check .` clean, `pytest -q` 21 passed in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` pass in `web/`. Seeded lifespan smoke returned the sample report (5 packages, 5 findings).
- Landed on work as 42aa916. Next unchecked item: P09-5.

---

## 13 December 2026, 20:00 UTC · reviewer · run 49155158144
- Batch: P09-3 round 2 and follow-ups P09-3-r1..r4 (all commit bd3ce64).
- Verdict: all approved. Round 1 findings 1–4 are fixed: real scan mode runs the shared `ensure_public` guard first, TLS 1.0–1.3 are probed explicitly with unreachable reported as one result, a no-cookie response passes the cookie check, and `/scans/[id]` renders failed scans with their stored error.
- Ran in `projects/09-securecheck`: fresh venv `pip install -r api/requirements-dev.txt`, `ruff check .` (clean), `pytest -q` (21 passed, includes later P09-4 tests) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` — all pass.
- Non-blocking notes: cookie check can still false-positive if the HTTPS fetch fails before `cookies_present` is set; legacy-TLS detection depends on the host OpenSSL security level.
- P09-4 (63d3b17) left for the next review batch.

## 14 Dec 2026, 22:08 UTC · builder · run 49403749410
- Batch: 1 item (P09-5 split first; P09-5a built)
- P09-5 split into P09-5a..d: risk scoring, AI-assisted explanations, scan history diffs, prioritised remediation.
- P09-5a built, commit 474abe2, handed to review: weighted 0–100 risk score and band stored on completed scans and shown on the report.
- Ran in `projects/09-securecheck`: fresh venv `pip install -r api/requirements-dev.txt`, `ruff check .` (clean), `pytest -q` (22 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` in `web/` — all pass.
- Landed on work (fast-forward to a065a25). Next unchecked item: P09-5b.

## 14 Dec 2026, 23:20 UTC · reviewer · run 49403749410
- Batch: 2 reviews (P09-4, P09-5a).
- Reviewed: P09-4 approved · P09-5a approved.
- Ran in `projects/09-securecheck`: fresh venv `pip install -r api/requirements-dev.txt`, `ruff check .` (clean), `pytest -q` (22 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` — all pass.
- P09-4 seeded dependency report verified (5 packages, 5 findings); empty/malformed 400, oversize 413, unknown report 404 reachable via list/get.
- P09-5a: score stored only on completed scans, band thresholds pinned by tests; failed/pending scans render no score.
- Landed verdicts on work. Next review queue empty; next unchecked item P09-5b.

## 16 Dec 2026, 01:03 UTC · builder · run 49688157912
- Batch: 1 item (P09-5b).
- P09-5b built, commit 79b9322, handed to review: per-finding plain-English explanations from a deterministic mock provider (default), persisted in `finding_explanations`, shown on the report, with an OpenAI-compatible provider opt-in and mock fallback.
- Ran in `projects/09-securecheck`: `pip install -r api/requirements-dev.txt`, `python -m ruff check .` (clean), `python -m pytest -q` (26 passed) in `api/`; `npm install`, `npm run lint`, `npm run typecheck` in `web/` — all pass.
- Landed on work (fast-forward to 6404d2f). Next unchecked item: P09-5c.

## 16 Dec 2026, 01:12 UTC · reviewer · run 49688157912
- Reviewed: P09-5b approved (round 1).
- Re-ran in `projects/09-securecheck`: `pip install -r api/requirements.txt -r api/requirements-dev.txt`, `python -m ruff check .` (clean), `python -m pytest -q` (26 passed) in `api/`; `npm install`, `npm run lint`, `npm run typecheck` in `web/`.
- Checked explanation persistence, mock default, no-key/error fallback, report rendering, table FK/cascade, README honesty; no findings.
- Landed verdict on work. Next review queue empty; next unchecked item P09-5c.

## 16 December 2026, 15:57 UTC · builder · run 49837927993
- Batch: 1 item
- P09-5c built (scan history + run-to-run diffs; commit 09fa027), handed to review
- Landed on work (4d2335c). Next unchecked item: P09-5d.

## 16 Dec 2026, 16:20 UTC · reviewer · run 49837927993
- Reviewed: P09-5c approved (round 1).
- Re-ran in `projects/09-securecheck`: fresh venv from `api/requirements.txt` + `requirements-dev.txt`, `python -m ruff check .` (clean), `python -m pytest -q` (30 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` — all pass.
- Checked history ordering/score change, new+resolved diff, first-scan and failed-run handling, explanation attachment, empty/loading states, README honesty; no blocking findings. Non-blocking: history fetch errors read as "No scans yet".
- Landed verdict on work. Next review queue empty; next unchecked item P09-5d.

## 16 December 2026, 23:27 UTC · builder · run 49930514461
- Batch: 1 item (limit 1)
- P09-5d built (prioritised fix-first remediation plan with clean state; commit 5ed029e), handed to review
- Landed on work (4aa401e). Next unchecked item: P09-6.

## 16 December 2026, 23:52 UTC · reviewer · run 49930514461
- Reviewed: P09-5d approved (round 1).
- Re-ran in `projects/09-securecheck`: fresh venv from `api/requirements.txt` + `requirements-dev.txt`, `python -m ruff check .` (clean), `python -m pytest -q` (33 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` — all pass.
- Checked severity ordering, remediation text reuse, clean-state message, failed-scan handling, README honesty; no blocking findings. Non-blocking: README "opens with" wording.
- Landed verdict on work. Next review queue empty; next unchecked item P09-6.

## 17 December 2026, 11:32 UTC · reviewer · run 50042377411
- No entries marked "Review: needed" in REVIEW.md; nothing reviewed, no changes beyond this log line.
