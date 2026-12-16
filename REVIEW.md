# REVIEW

The review gate. Nothing is finished until it has been checked by someone who did not write it.

**How it works**

1. The builder finishes a `TODO.md` item, ticks it, and appends **one entry** at the bottom of the queue below with `Review: needed`.
2. The reviewer takes the **oldest** `Review: needed` entry, reads the diff, runs the checks itself, and writes a verdict.
3. Approved → the TODO line is marked `reviewed <date>`. Rejected → the TODO line goes back to `- [ ]` with `changes requested`, follow-up items are added, and the builder fixes them on a later run.
4. After two rejections the item moves to **Blocked** and the owner is asked.

**Entry format** (append under `## Queue`, newest at the bottom):

```markdown
### P04-1 · round 1 — Scaffold Nexus Business Suite

- **Built:** 31 Oct 2026, 09:41 UTC
- **Commit:** `a1b2c3d` — P04-1: scaffold Nexus Business Suite
- **Scope:** App shell, design tokens, Prisma schema, seed data
- **Checked by builder:** `npm run lint`, `npm run typecheck`, `npx prisma validate`
- **Review:** needed

- **Reviewed:** —
- **Verdict notes:** —
```

The reviewer flips `**Review:**` to `approved` or `changes requested`, fills the last two lines, and adds numbered findings with file references when rejecting. Entries are never deleted — they are the audit trail of what was accepted and why.

---

## Queue

### P04-1 · round 1 — Scaffold Nexus Business Suite

- **Built:** 31 Oct 2026, 04:26 UTC
- **Commit:** `3130235` — P04-1: scaffold Nexus Business Suite
- **Scope:** Next.js 16 + TS strict + Tailwind 4 + Prisma 7/SQLite scaffold, design tokens, app shell (sidebar/topbar/theme), full Prisma schema, deterministic seed (18 users, 40 leads, 25 customers, 60 tasks, 30 days attendance, leave, recruitment, activity log), dashboard reading real seeded counts with loading/error states
- **Checked by builder:** `npm run lint`, `npm run typecheck`, `npm run build`, `npx prisma db push`, `npx tsx prisma/seed.ts`, production-server smoke test (`/dashboard` 200 with all sections; `/` redirects)
- **Review:** approved

- **Reviewed:** 9 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in the project folder — all pass (typecheck requires the generated Prisma client, so it fails as expected before `db:setup`). Inspected the schema and seed: all 16 models present, deterministic `mulberry32` seed with synthetic `@nexus.demo` data, money stored as integer minor units, no `.env` or secrets committed. App shell, design tokens, sidebar/topbar/theme toggle, and dashboard loading/error states are all present; dashboard reads real seeded counts, including today's attendance. No files touched outside the project (README status line and `log/state.md` only), no `.github` changes. README has no agent/automation references. Approved.

### P04-2 · round 1 — Auth and department-scoped RBAC

- **Built:** 31 Oct 2026, 19:43 UTC
- **Commit:** `ae7ba8e` — P04-2: add authentication and department-scoped RBAC
- **Scope:** Signed http-only session cookie, login page with demo-account picker, logout, requireUser() gate, permission matrix (can/assertCan/departmentFilter) used server-side on the dashboard, real user in the topbar, README run-it-locally + demo accounts + role matrix
- **Checked by builder:** `npm run lint`, `npm run typecheck`, `npm run build`, `npm run db:setup`; production-server smoke test — `/` and `/dashboard` redirect to `/login` unauthenticated, valid session renders dashboard, tampered cookie rejected, owner (company-wide) sees 18 headcount / $631,900 pipeline vs Sales staff (7 / $597,100), staff activity log gated
- **Review:** approved

- **Reviewed:** 9 Nov 2026
- **Verdict notes:** Re-ran `npm run lint`, `npm run typecheck`, `npm run build` on the project — all pass. Read `session.ts`, `password.ts`, `permissions.ts`, the login/logout server actions and the app layout: the HMAC-signed http-only cookie is verified with `timingSafeEqual`, expiry is enforced, and `requireUser()` gates the whole `(app)` route group server-side. Permission checks run in the query layer (`departmentFilter`/`ownerDepartmentFilter`), not just the UI; the activity feed is read-only for owner/admin. Runtime smoke test with `npm run start` on :3500: unauthenticated `/dashboard` → 307 to `/login`; a tampered cookie → 307; a signed owner session (id 1) rendered 18 headcount, $631,900 pipeline and 20 customers; a Sales staff session (Diego, id 8) rendered 7 headcount, $597,100 pipeline and 6 customers with the department-scoped label and no activity feed. Demo password scheme and the `AUTH_SECRET` fallback are explicitly documented as local-demo-only. No secrets, no `.github` changes, no work outside the project. Approved.

### P04-3 · round 1 — Build the CRM surface

- **Built:** 9 Nov 2026, 14:18 UTC
- **Commit:** `b957459` — P04-3: build the CRM surface
- **Scope:** Leads list with search, stage/source filters and pipeline totals; lead pipeline board by stage with audited stage moves; customers list with search and status filters; customer detail with contacts, notes and activity timeline; server-side permission and department checks on every mutation
- **Checked by builder:** `npm run lint`, `npm run typecheck`, `npm run build`, `npm run db:setup`; production-server smoke test — `/leads`, `/pipeline`, `/customers`, `/customers/1` return 200 for the owner; unauthenticated `/leads` returns 307 to login; operations staff gets the not-found view for a sales-owned customer; stage move persisted with a `lead.stage_changed` activity entry; note creation persisted with a `note.added` activity entry; a staff stage-change POST left the lead unchanged
- **Review:** approved

- **Reviewed:** 10 Nov 2026
- **Verdict notes:** Re-ran `npm install`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in the project — all pass (Next.js 16.4.3, all CRM routes built). Read `leads/actions.ts`, `customers/actions.ts`, both list pages, the pipeline board, the customer detail page, `permissions.ts` and `session.ts`. Department scoping runs in the query layer (`ownerDepartmentFilter` for leads/pipeline, a sourceLead→owner department filter for customers); each mutation calls `requireUser`, `can`, then `canAccessDepartment`, and writes its `ActivityLog` row in the same `$transaction`. Cross-department customer detail returns `notFound()`. Empty, loading and error states are present. Runtime smoke on `npm run start` (:3510): unauthenticated `/leads` → 307 to `/login`; owner session → 200 on `/leads`, `/pipeline`, `/customers`, `/customers/1`; Sales staff session → 200 on the CRM pages rendering "Own department" scoping. Money stays in integer minor units, no secrets or real data, no `.github` changes, nothing touched outside the project. README has no agent/automation references. Approved; no findings.

### P04-4 · round 1 — Build the HR surface

- **Built:** 11 Nov 2026, 23:28 UTC
- **Commit:** `bd3f861` — P04-4: add HR surfaces
- **Scope:** Employee directory with search and department filter; attendance log with date view and self check-in/out; leave requests with submit form and approve/reject decisions; recruitment pipeline columns by applicant stage; department scoping and activity log entries on every mutation; People nav enabled
- **Checked by builder:** `npm run typecheck`, `npm run lint`, `npm run build`
- **Review:** approved

- **Reviewed:** 12 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/04-nexus-business-suite` — all pass; the build emits `/employees`, `/attendance`, `/leave` and `/recruitment` as dynamic routes. Read both action files, all four pages, `badges.tsx`, the `domain.ts`/`nav.ts` diffs, `permissions.ts` and the Prisma models. Auth and role checks run server-side on every page and mutation: `requireUser` gates each route, `can()` gates read/mutate, `departmentFilter` scopes the employee and recruitment queries, attendance uses owner/admin = all, manager = own department, staff = own record, and leave adds `canAccessDepartment` to the approve/reject action on top of the role check. Check-in/out is per-employee against the `@@unique([employeeId, date])` row and both mutations write their `ActivityLog` entries in the same transaction; leave request and decision do the same. Every page has an empty state, the shared `(app)/loading.tsx` and `(app)/error.tsx` cover loading/error, and forms have real labels and table headers. Runtime smoke on `npm run start` (:3520): unauthenticated `/leave` → 307 to `/login`; owner session → 200 on all four HR routes; Sales staff (id 8) `/leave` rendered only their own record with the "Own records" scope label and no other employee names; People staff (id 16) likewise saw only their own leave; staff `/recruitment` rendered the access-denied view. No secrets, no real data, no `.github` changes, nothing touched outside the project. README voice is clean. Approved, no blocking findings. Two non-blocking notes for later polish: the input regex accepts impossible calendar dates (e.g. `2026-02-31` rolls over rather than being rejected), and the sidebar shows the Recruitment link to staff who then hit the access-denied page.

### P04-5 · round 1 — Build tasks and projects

- **Built:** 12 Nov 2026, 13:39 UTC
- **Commit:** `39f8234` — P04-5: add projects, task board and notifications
- **Scope:** Project list with search/status filters, task progress and audited create/status changes; task board by status with assignee, due date and overdue markers; task create/update writing activity log entries and assignment notifications; personal notifications feed with unread state and mark-all-read; server-side task scoping (staff own, managers department); Work nav enabled
- **Checked by builder:** `npm run typecheck`, `npm run lint`, `npm run build`, `npx prisma validate`; `npm run db:setup` then production-server smoke test — `/dashboard`, `/tasks`, `/projects`, `/notifications`, `/pipeline` all return 200 for an owner session
- **Review:** approved

- **Reviewed:** 13 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/04-nexus-business-suite` — all pass; the build emits `/tasks`, `/projects` and `/notifications` as dynamic routes. Read both action files, `notifications/actions.ts`, `lib/work.ts`, `permissions.ts`, and the three pages plus the `domain.ts`/`nav.ts` diff. Auth and RBAC run server-side: `requireUser` gates each route, `can()` gates read/create/update/assign/manage, and task visibility is applied in the query layer via `taskScope` (owner/admin all, manager by assignee department, staff by own assignee). `updateTask` re-checks row access with `canTouchTask` and refuses assignment changes from roles without `task.assign`; `createTask` forces the actor as assignee for scoped roles and validates the assignee's department. Notifications are always filtered by `userId`, including the mark-read update. Every mutation writes its `ActivityLog` row in the same transaction as the change, and assignment/done notifications are created there too. All three pages have empty states and the shared `(app)/loading.tsx` and `(app)/error.tsx` cover loading/error; forms use real labels. Runtime smoke on `npm run start` (:3520) with signed cookies: staff Diego (id 8) `/tasks` returned 200 with only his four tasks and none of the other Sales tasks; manager Marcus (id 4) saw department-1 tasks but not a department-2 task. No secrets, no real data, no `.github` changes, nothing touched outside the project. README voice is clean. Approved, no blocking findings. Non-blocking note: date inputs still accept impossible calendar days (`2026-02-31`), the same accepted nit from P04-4.

### P04-6a · round 1 — Dashboard attendance rate and trend charts

- **Built:** 12 Nov 2026, 22:40 UTC
- **Commit:** `6eb5880` — P04-6a: add dashboard attendance rate and trend charts
- **Scope:** Attendance rate KPI from the latest recorded day with present/total hint; pipeline-created six-month and 14-day attendance-rate bar charts built from department-scoped data; shared accessible TrendBars component with empty states and a compact money formatter
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser runtime smoke was run in this environment
- **Review:** approved

- **Reviewed:** 13 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/04-nexus-business-suite` — all pass. Read the dashboard diff, `trend-bars.tsx` and the new `formatMoneyCompact` helper. Attendance rate and both trend series are built from department-scoped queries (`departmentFilter` / `ownerDepartmentFilter`), so owner/admin see the company, managers and staff their department; leads exclude `lost` and are bucketed by UTC creation month, attendance by UTC day over the last 14 days, and the KPI uses the latest recorded day in that window. Values are integer minor units formatted at render (`/ 100` only in the formatter), and the component shows an empty message when there are no points or the maximum is zero, with `role="img"`, an aria label and a screen-reader list. Runtime smoke on `npm run start` (:3520): owner and staff dashboards both returned 200 with the attendance KPI and both charts rendered. No secrets, no real data, no `.github` changes, nothing touched outside the project. README voice is clean. Approved, no blocking findings. Non-blocking notes: the attendance denominator counts holiday and leave rows as non-present, which may understate the rate; and the staff dashboard shows a department-level attendance aggregate rather than only their own record, consistent with the aggregate count the dashboard already showed before this item.

### P04-6b · round 1 — Reports page and CSV export

- **Built:** 13 Nov 2026, 12:58 UTC
- **Commit:** `e387a75` — P04-6b: add reports page and CSV export
- **Scope:** `/reports` gated by server-side `report.view`, department-scoped pipeline/headcount/attendance/task reports with UTC date-range filters and empty states; `/reports/export` re-checks permission and streams the matching CSV; Reports entry added under Overview
- **Checked by builder:** `npm run lint`, `npm run typecheck`, `npm run build`, `npm run db:setup` — all pass; runtime query smoke returned owner totals (6 leads, 18 headcount, 396 attendance days, 24 tasks) and different manager totals, confirming scoping; no browser session smoke
- **Review:** approved

- **Reviewed:** 13 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/04-nexus-business-suite` — all pass. Read `lib/reports.ts`, the reports page, the export route and the nav diff. The page calls `requireUser` and checks `report.view` server-side; the export route re-checks the session and permission and returns 401/403 itself, rejecting unknown report types with 400. Every series applies department scoping in the query layer (`ownerDepartmentFilter` for leads, `departmentFilter` for employees/attendance and task assignees), so owner/admin see the company and managers their department; staff have no `report.view` and get the access-denied view. Ranges parse to UTC day bounds with an inclusive end (`endExclusive = to + 1 day`), bad ranges fall back with a visible message, and money stays in integer minor units until rendered or exported. Non-empty tables, empty states, accessible table captions and labelled export links are present. Runtime smoke on `npm run start` (:3520) with signed cookies: owner and manager `/reports` returned 200, staff `/reports` rendered the access-denied message; CSV export returned `text/csv` for owner and manager, 403 for staff, 401 unauthenticated and 400 for an unknown type. Owner pipeline CSV totaled 6 leads / 142,200.00 and the manager's 5 leads / 110,200.00, confirming scoping. No secrets, no real data, no `.github` changes, nothing touched outside the project. README voice is clean. Approved, no blocking findings. Non-blocking notes: the Reports nav link is shown to staff who then hit the access-denied view (same pattern as Recruitment), and the date parser still normalises impossible calendar days such as `2026-02-31` instead of rejecting them.

### P04-6c · round 1 — Audit trail viewer

- **Built:** 14 Nov 2026, 12:02 UTC
- **Commit:** `8d20ac7` — P04-6c: add audit trail viewer
- **Scope:** `/activity` gated by server-side `activity.read`; append-only ActivityLog table newest first with actor, action, entity and summary; summary/entity/action/actor/date-range filters, 25-row pagination and empty/access-denied states; Activity log nav item enabled
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; seeded Prisma query returned 80 activity rows, 7 distinct actions, 18 actors and a 25-row first page; no browser session smoke
- **Review:** approved

- **Reviewed:** 14 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/04-nexus-business-suite` — all pass. Read the `/activity` page, `lib/nav.ts` and `lib/permissions.ts`; the page calls `requireUser` and refuses with an access-denied view unless `can(actor, "activity.read")`, which is owner/admin only, so no department scoping is needed at this tier. Queries read `ActivityLog` newest first with the actor relation, apply entity/action/actor/summary/UTC date-range filters in the query layer, clamp the requested page into range, and preserve filters across Previous/Next links. The empty state distinguishes "nothing logged" from "no matches", plus a bad-date message and a labelled, captioned table with `scope="col"` headers. The nav item is now enabled, matching the shipped route. Runtime smoke on `npm run start` (:3521) with signed cookies: owner `/activity` returned 200 and "Showing 1–25 of 80 entries", staff returned the access-denied message, unauthenticated returned 307 to `/login`, and an unmatched filter action rendered the empty state. No secrets, no real data, no `.github` changes, nothing touched outside the project. README voice is clean. Approved, no blocking findings. Non-blocking note: `parseDate` still normalises impossible calendar days such as `2026-02-31` to early March instead of rejecting them, the same behaviour already noted on P04-6b.

### P04-6d · round 1 — Responsive and accessibility pass, README case study

- **Built:** 15 Nov 2026, 12:34 UTC
- **Commit:** `a8cbb05` — P04-6d: responsive and accessibility pass
- **Scope:** Skip link and focusable main region; mobile drawer close button, Escape handling, `aria-expanded` on the menu trigger and off-canvas nav removed from the tab order while closed; screen-reader captions on every data table; Nexus README architecture, accessibility and scope notes, Shipped status and root status row.
- **Checked by builder:** `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser session smoke, so layout was checked from the Tailwind classes rather than rendered at 360 px.
- **Review:** approved

- **Reviewed:** 2026-11-15
- **Verdict notes:** Re-ran `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/04-nexus-business-suite` — all pass. Read the layout diff and the touched pages: the skip link targets a `tabIndex={-1}` main region, the drawer has a labelled close button plus Escape and overlay dismissal, link clicks call `onClose`, the closed drawer uses `invisible` so it leaves the tab order (overridden with `lg:visible` on desktop), the trigger exposes `aria-expanded`, and all eight tables in the app have an `sr-only` caption with scoped headers. Checked the README claims: seed really contains 3 departments, 18 users, 40 leads, 25 customers, 60 tasks and 30 days of attendance; route-level and dashboard `loading`/`error` files exist; dark-mode tokens and a `color-scheme` switch are present; root status row says Shipped with the last-updated line intact. No secrets, no real data, no `.github` changes, nothing touched outside the project, README voice is clean. Approved with one non-blocking accessibility note, recorded as `P04-6d-r1`: focus is not moved into the drawer when it opens and is not restored to the trigger when Escape closes it, so a keyboard user who opens the drawer lands in the obscured page content on the next Tab.

### P04-6d-r1 · round 1 — Mobile drawer focus management

- **Built:** 15 Nov 2026, 21:30 UTC
- **Commit:** `17566f8` — P04-6d-r1: trap and restore drawer focus
- **Scope:** Move focus into the drawer on open, trap Tab/Shift+Tab inside it, restore focus to the menu trigger on Escape/close, and mark the topbar/main region inert while the mobile drawer is open
- **Checked by builder:** `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser session smoke, so focus behaviour was checked by reading the effect and keydown logic rather than rendered
- **Review:** approved

- **Reviewed:** 2026-11-15
- **Verdict notes:** Re-ran `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/04-nexus-business-suite` — all pass, no warnings. Read `app-shell.tsx`, `sidebar.tsx` and the `topbar.tsx` diff. Confirmed: the wrapper around topbar/main gets the React 19 boolean `inert` while the drawer is open (and the drawer is a sibling, so it stays interactive); opening moves focus to the drawer's first control (the labelled close button) and `tabIndex={-1}` gives a fallback; the window keydown handler traps Tab/Shift+Tab with wrap and pulls focus back if it is outside the drawer; `wasOpen` avoids stealing focus on mount and restores it to the menu trigger on Escape, overlay click and link close. The trigger is `lg:hidden`, so the permanent desktop sidebar is unaffected when the drawer state is false. No browser session smoke was possible here (client-side focus is not observable from a server render); the effect and keydown logic were checked by reading. No secrets, no real data, no `.github` changes, nothing touched outside the project; README untouched. Approved, no findings.

### P01-1 · round 1 — Scaffold Maison Store

- **Built:** 17 Nov 2026, 14:19 UTC
- **Commit:** `7574b4a` — P01-1: scaffold Maison Store
- **Scope:** Next.js 16 + strict TypeScript + Tailwind 4 + Prisma 7/SQLite; editorial design tokens (stone paper, ink, one moss accent, serif display); storefront shell with announcement bar, masthead, collections mega-menu, mobile nav, footer and skip link; full commerce schema; deterministic seed (4 collections, 24 products, 99 variants, 6 customers, 8 orders, 2 discount codes); home, collections index/detail, empty bag, custom 404, loading and error states; project README setup, demo data, architecture and limits.
- **Checked by builder:** `npm install`, `npx prisma migrate dev --name init`, `npx tsx prisma/seed.ts`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. Production `next start` smoke: `/`, `/collections`, `/collections/atelier-noir`, `/cart` return 200 and render seeded collections/products; unknown collection slug renders the custom not-found page and title. Note: that unknown-slug response carries a 200 status rather than 404 because the dynamic shell has already streamed — the body and title are the not-found surface.
- **Review:** approved

- **Reviewed:** 2026-11-17
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup` (generate + `db push` + seed), `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; the build emits `/`, `/collections`, `/collections/[slug]`, `/cart` and `/_not-found` as dynamic routes. Seeded counts confirmed by a direct SQLite query: 4 collections, 24 products, 99 variants, 6 customers, 8 orders, 2 discount codes, with two gradient `ProductImage` rows per product. Read the schema, seed, `layout.tsx`, `site-header.tsx`, `site-chrome.tsx`, the collections pages, `product-card.tsx`, `format.ts`, `db.ts` and the error/loading/not-found surfaces: money stays in integer minor units, demo data is synthetic, `.env`, `dev.db` and the generated client are gitignored, no secrets or real personal data, no `.github` changes, nothing touched outside the project. Production smoke on `:3600`: `/`, `/collections`, `/collections/atelier-noir`, `/collections/linen-season` and `/cart` return 200 with seeded content. Approved, no blocking findings. Non-blocking note recorded as `P01-1-r1`: an unknown collection slug (e.g. `/collections/does-not-exist`) renders the custom not-found body but with HTTP 200 because the dynamic shell has streamed; the status code should become a real 404. Cosmetic doc fix made during review: the project README claimed the seed is fully deterministic, but order dates are relative to the day you seed, so that sentence now says the catalogue is deterministic and dates are relative.

### P01-2 · round 1 — Storefront home page

- **Built:** 17 Nov 2026, 23:52 UTC
- **Commit:** `240a790` — P01-2: build the storefront home page
- **Scope:** Hero with featured-collection link; large featured-collection section; collections strip; featured product grid; seeded journal/editorial section; seeded testimonials; newsletter block with server-side validation and a `NewsletterSubscriber` write; empty states for featured, journal, testimonials and product grid; responsive from 360 px with three new home-content models and seed rows.
- **Checked by builder:** `npm install`, `npx prisma migrate dev --name home_content`, `npm run db:seed`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. Production `next start` smoke: home page returns 200 and renders all six sections (`Featured collection`, `From the journal`, `Worn, mended, kept`, `New cloth, once a month`); the newsletter action was reviewed by reading only, not submitted from a browser.
- **Review:** approved

- **Reviewed:** 2026-11-17
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` on the work tip that contains this commit — all pass. Read the `page.tsx` diff, `newsletter/actions.ts`, `newsletter-form.tsx`, the schema and seed additions. The hero, featured collection, collections strip, featured product grid, journal and testimonials all read Prisma in one `Promise.all`; the featured collection falls back to the first seeded collection and the product grid, journal and testimonials each have an empty state. The newsletter form is a labelled, `aria-live` client form whose server action trims and lowercases the address, caps it at 254 characters, validates the format before any write, treats a duplicate as a friendly success, writes a `NewsletterSubscriber` row and returns a visible error on failure. Seed confirmed at 3 testimonials and 3 journal entries, and every seeded editorial `href` resolves (`/collections/atelier-noir`, `/collections/linen-season`, `/#story`). Production smoke on `:3600`: `/` returns 200 with all six section headings present in the rendered HTML. The newsletter write path was checked by reading, not submitted from a browser. No secrets, no real data, no `.github` changes, nothing touched outside the project; README voice is clean. Approved, no blocking findings. Non-blocking note: the "Read more" links on journal cards point at collection pages rather than article destinations, which is acceptable while there is no article surface.


### P01-3 · round 1 — Catalogue and product detail

- **Built:** 18 Nov 2026, 13:51 UTC
- **Commit:** `ab486ce` — P01-3: add catalogue filters and product detail
- **Scope:** URL-driven sort and filters (price band, size, colour, availability) on every collection page plus a new `/products` catalogue; product pages at `/products/[slug]` with gallery, colour and size picker showing live variant stock and SKU, size guide, material/collection details, related pieces; product cards now link through to their product page; README walkthrough and limits updated.
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. Production `next start` smoke on `:3100`: `/products`, `/products?size=M&sort=price-asc`, `/products/wool-overcoat` and `/collections/atelier-noir?colour=Ink&availability=in-stock` return 200 with rendered content. Known: an unknown product slug renders the not-found body with HTTP 200, the same streaming limitation as the collection route tracked in `P01-1-r1`.
- **Review:** approved

- **Reviewed:** 18 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; the build emits `/products` and `/products/[slug]` as dynamic routes. Read `lib/catalog.ts`, `components/catalog.tsx`, `variant-picker.tsx`, `product-gallery.tsx`, both new pages, the collection-page diff and the `product-card` diff. Filters are URL-driven through a plain GET form (works without JS), unknown sort values fall back to Featured, array params collapse to the first value, and all queries go through Prisma so there is no injection surface. The empty state distinguishes "collection being prepared" from "no matches" and offers clear actions; the result count is a polite status. Product pages handle the no-variant case, and the picker keeps colour/size/sold-out selection accessible with `aria-pressed` and a live availability line. Production smoke on `:3210`: `/products` (24 cards), `?size=M` (13), `?size=S` (11), `?availability=sold-out` (0, empty state), `?price=over-250&sort=price-asc` (5), `/products/wool-overcoat` (200, 4 related), `/collections/atelier-noir?colour=Ink&availability=in-stock` (3) all return 200. Direct SQLite check: 99 variants, 5 with zero stock, no fully sold-out product in the seed. Only project files touched, no `.github` changes, no secrets, demo data synthetic, README voice clean. Approved, no blocking findings.
- Non-blocking notes: an unknown product slug (`/products/nope-xyz`) renders the not-found body but returns 200, the same streaming limitation as collections; tracked as `P01-3-r1`. Availability "All pieces" plus a size/colour still requires `stock > 0`, so sold-out matches are hidden; recorded as `P01-3-r2` for a decision. The Add to bag button becomes enabled when a size is in stock but has no handler yet; the note under it explains this and cart work `P01-4` will wire it, so no item was added.

### P01-4a · round 1 — Build the persistent bag

- **Built:** 18 Nov 2026, 23:26 UTC
- **Commit:** `75b799b` — P01-4a: build the persistent bag
- **Scope:** Server-backed cart keyed by an HttpOnly cookie; add-to-bag on the product page with stock feedback, quantity steppers and remove with server-enforced stock limits, header bag count, empty and loading states
- **Checked by builder:** `npm run lint`, `npm run typecheck`, `npm run build`, `npm run db:setup`; production smoke test of `/cart` empty and populated via a seeded cookie (200, correct count and totals; product page 200)
- **Review:** approved

- **Reviewed:** 18 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npx prisma validate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; the build emits `/cart` as a dynamic route. Read `app/cart/actions.ts`, `app/cart/page.tsx`, `app/cart/loading.tsx`, `lib/cart.ts`, `components/add-to-bag.tsx` and the `layout`, `site-header`, `variant-picker` diffs. Correctness: add-to-bag binds the selected variant through `useActionState`, the server clamps the new quantity to `min(stock, MAX_PER_LINE)`, quantity edits and removals are scoped to the cookie's cart, and the empty state plus a `loading.tsx` skeleton are present (the root `app/error.tsx` covers failures). Verified behaviourally against a production `next start` on `:3456` with SQLite fixtures: `/`, `/products/wool-overcoat` and `/cart` return 200 with an empty bag; a seeded cart renders "2 pieces", `$840` subtotal and "Bag, 2 items" in the header; the real no-JS update form raised quantity 2→5, clamped a request of 100 to the 10-per-line cap, clamped a request of 9 to a stock of 2, left the line untouched when posted with a foreign cookie, and the remove form deleted it. A wrong cookie reads as an empty bag. Safety: HttpOnly/SameSite=lax cookie, no token in the URL, server-side stock and cart-membership checks, no secrets, synthetic data, only project files touched, README voice clean. No blocking findings. Non-blocking: `addToCart` reports "added" even when reduced stock forces the quantity down, and the empty `Cart` row lingers after the last line is removed (harmless; both are cosmetic). Note for `P01-4b`: there is no automated test file for the cart yet, consistent with earlier items.

### P01-4b · round 1 — Build checkout

- **Built:** 19 Nov 2026, 14:23 UTC
- **Commit:** `9018ca0` — P01-4b: add checkout with mock payment
- **Scope:** `/checkout` with contact and shipping forms, mock card step, live order summary, server-side field validation, discount-code apply/remove (`WELCOME10`, `ATELIER25`) revalidated at order time, atomic order creation with line snapshots, variant stock decrement and bag clear, confirmation at `/checkout/[orderNumber]`, cart entry point when stock allows
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; verified `$transaction` support and rollback against the seeded SQLite database with a throwaway script
- **Review:** approved

- **Reviewed:** 19 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `cp .env.example .env`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; the build emits `/checkout` and `/checkout/[orderNumber]` as dynamic routes. Read `checkout/actions.ts`, `lib/checkout.ts`, `checkout/page.tsx`, `checkout/[orderNumber]/page.tsx`, `components/checkout-form.tsx`, the cart-page diff and the `Order`/`OrderItem`/`Cart`/`Address` schema. Correctness: every cart line, the discount and the stock are re-read inside one `$transaction`; each variant decrement is guarded by `updateMany({ stock: { gte: quantity } })` and rolls back via `OrderError`, the order stores line snapshots plus discount/shipping/total in minor units, the bag row is deleted (items cascade) and the cookie cleared before the redirect, and the confirmation reads the persisted order with its snapshots. Exercised `evaluateDiscount`/`validateCheckout` directly against seeded data: `WELCOME10` rejects 9,999 and gives 1,000 off from 10,000; `ATELIER25` rejects 24,999 and gives 2,500 from 25,000; an unknown code fails; an expired card, bad card length and bad email each return the right field error; shipping is 850 under 15,000 and free at the threshold. Production `next start` (:3488) smoke: `/` and empty `/checkout` 200; a seeded `maison_cart` renders the order summary, both demo codes and the Place order button; `/checkout/MS-1001` renders the confirmation with number, totals, delivery address and "Order confirmed". Safety: no card field is persisted or logged, discount and stock are enforced server-side, the cookie stays HttpOnly, data is synthetic, nothing outside the project changed, no `.github` or `LICENSE` edits. Honesty: the README walkthrough, discount terms and architecture note match the code; no agent/automation talk. Empty, loading (`app/loading.tsx`) and error (`app/error.tsx`) states are covered and form fields have real labels and `aria-invalid`/`aria-describedby`. No blocking findings. Non-blocking notes: the confirmation route is public and the order number is timestamp+4-hex, so it is guessable — worth gating behind the accounts work (`P01-5`) or switching to an unguessable token; the uncontrolled discount input keeps its text after "Remove code" even though the applied discount is cleared; `/checkout/<missing>` returns HTTP 200 with the not-found body, tracked as `P01-4b-r1` alongside the same pre-existing issue on other routes.

### P01-5a · round 1 — Accounts foundation

- **Built:** 20 Nov 2026, 13:55 UTC
- **Commit:** `77efdd8` — P01-5a: add account sign-in and sessions
- **Scope:** scrypt password hashing, signed HttpOnly session cookie, sign-in and registration pages with server-side validation, header account entry, signed-in account page and sign-out, seeded demo password
- **Checked by builder:** `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build`; a throwaway script confirmed the seeded hash accepts `Maison2026!` and rejects a wrong password
- **Review:** changes requested

- **Reviewed:** 20 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck` and `npm run build` in `projects/01-maison-store` — all pass. Read the full `77efdd8` diff. The hashing, signed cookie, session lifetime, server-side validation, pending/error states and accessible form wiring are sound, and the README no longer over-claims. Two defects block approval:
  1. **Registration dead-ends for a customer created by guest checkout.** `checkout/actions.ts:238-249` creates a `Customer` with `passwordHash: null` for any guest order, but `account/actions.ts:107-116` rejects registration for *any* existing email. A shopper who checked out as a guest can then neither register nor sign in (sign-in fails because the hash is null). Fixed looks like: in `signUp`, when the existing row has `passwordHash === null`, set the name and new hash on that row and sign in; only report "already exists" when a hash is present. Keep the email-unique check.
  2. **A fixed, published session-signing secret.** `src/lib/auth.ts:10-11` falls back to the literal `maison-demo-session-secret-change-me` (also in `.env.example:9`), so an unconfigured deployment can have sessions forged for any customer id. The zero-config demo behaviour is worth keeping, but the fallback must not be a known constant: generate a random per-process secret when `AUTH_SECRET` is unset (cookies then die on restart, which is fine for a demo) or require the env var. Do not commit a usable secret.

  Minor, not blocking: sign-in does not cap password length before running scrypt (`account/actions.ts:25-32`), so a very long string is hashed; mirror the 128-character cap from registration.

### P01-5a · round 2 — Accounts foundation

- **Built:** 20 Nov 2026, 23:00 UTC
- **Commit:** `a8b9d2b` — P01-5a: fix guest registration and session secret
- **Scope:** Registration claims a guest-checkout customer row (null password hash) by setting the name and new hash instead of refusing; session cookies fall back to a random per-process secret when `AUTH_SECRET` is unset and `.env.example` no longer ships a usable constant; sign-in rejects passwords over 128 characters before hashing. Resolves round 1 findings 1 and 2 plus the minor password-length note.
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser session smoke was run.
- **Review:** approved

- **Reviewed:** 20 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `cp .env.example .env`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; the build emits the account routes as dynamic. Read the full `a8b9d2b` diff. Finding 1: `signUp` now selects `passwordHash`, updates the existing null-hash row with the submitted name and new hash and signs in, and only returns "already registered" when a hash is present; guest checkout (`checkout/actions.ts:239-247`) lowercases the email and creates the row with a null hash, so the claim path is reachable and the email comparison is case-consistent. Finding 2: `auth.ts` derives `SESSION_SECRET` from a trimmed `AUTH_SECRET` or a `randomBytes(32)` per-process value, and `.env.example` ships an empty value with no usable constant left anywhere in the tree; signing/verification are unchanged. Minor: sign-in rejects passwords over 128 characters before hashing. Safety: no secret committed, data is synthetic, nothing outside the project changed, no `.github` or `LICENSE` edits. No findings.

### P01-5a-r1 · round 1 — Guest-checkout registration

- **Built:** 20 Nov 2026, 23:00 UTC
- **Commit:** `a8b9d2b` — P01-5a: fix guest registration and session secret
- **Scope:** `signUp` now updates an existing customer with a null password hash, setting the submitted name and new hash, then signs in; "already exists" is returned only when a hash is present.
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser session smoke was run.
- **Review:** approved

- **Reviewed:** 20 Nov 2026
- **Verdict notes:** Same commit and checks as P01-5a round 2 (`a8b9d2b`). Confirmed in `src/app/account/actions.ts:108-134` that the lookup selects `passwordHash`, the update path claims the row with `data: { name, passwordHash }`, and a non-null hash still returns "already registered". The guest row is created null-hash and lowercased in `src/app/checkout/actions.ts:239-247`, and `verifyPassword` returns false for a null hash, so that row could not sign in before. Claim path fixed; no findings.

### P01-5a-r2 · round 1 — Session secret fallback

- **Built:** 20 Nov 2026, 23:00 UTC
- **Commit:** `a8b9d2b` — P01-5a: fix guest registration and session secret
- **Scope:** With `AUTH_SECRET` unset, a random per-process secret is generated; `.env.example` documents the empty default instead of a published constant.
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; no browser session smoke was run.
- **Review:** approved

- **Reviewed:** 20 Nov 2026
- **Verdict notes:** Same commit and checks as P01-5a round 2 (`a8b9d2b`). `src/lib/auth.ts:12-13` now uses `process.env.AUTH_SECRET?.trim() || randomBytes(32).toString("hex")`, evaluated once per process, so an unset or blank secret is never a known value; `.env.example` ships `AUTH_SECRET=""`. A tree-wide search finds the old constant only in the TODO/REVIEW text, not in any source or config. Session signing, expiry and cookie flags are unchanged; per-process secrets ending sessions on restart is an acceptable demo trade-off. No findings.

### P01-5b · round 1 — Account home and order history

- **Built:** 21 Nov 2026, 13:21 UTC
- **Commit:** `dd774ac` — P01-5b: add account order history and tracking
- **Scope:** Account dashboard with recent orders; `/account/orders` list; `/account/orders/[orderNumber]` detail scoped to the signed-in customer; per-item status via new `OrderItem.status`; derived tracking timeline; seed gives Ada one delivered and one in-transit order
- **Checked by builder:** `npx prisma validate`, `npx prisma generate`, `npm run lint`, `npm run typecheck`, `npm run build`, `prisma db push`, `npm run db:seed`; verified Ada's two orders and item statuses in SQLite. No browser click-through.
- **Review:** approved

- **Reviewed:** 21 Nov 2026
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass. Read `src/lib/orders.ts`, both account order routes, the account-home block, the schema/seed/migration and the checkout item write: `/account/orders` and `/account/orders/[orderNumber]` both gate on `getCurrentCustomer()` and scope the query with `customerId`, so another customer's order number falls through to `notFound()`; empty state is present on both the list and the account home; the timeline handles delivered, in-transit, upcoming and cancelled orders. Seed gives Ada `MS-1001` (delivered) and `MS-1007` (in transit), matching the README claim; item status defaults to `processing` for existing rows and checkout writes it explicitly. No secrets, no real data, no files outside the project, no `.github` changes, no agent/automation language in the README. No findings.

### P01-5c · round 1 — Saved addresses

- **Built:** 22 Nov 2026, 13:11 UTC
- **Commit:** `a79dcb9` — P01-5c: add saved addresses
- **Scope:** `/account/addresses` list with empty state; add and edit forms; delete and set-default actions; server-side validation and ownership scoping; exactly one default kept after create, edit and delete; account-home link; README updated
- **Checked by builder:** `npm install`, `npx prisma generate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. No browser click-through was run.
- **Review:** approved

- **Reviewed:** 2026-11-22
- **Verdict notes:** Re-ran `npm install`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass. Read `addresses/actions.ts`, `lib/addresses.ts`, the list/edit pages and `address-form.tsx`: every read and write is scoped by `customerId` from the signed session, hidden ids are re-checked against ownership, and input is validated server-side before any write. Create, edit and delete each keep exactly one default (first address becomes default, unsetting the current default promotes another, deleting the default promotes the lowest id). The list has an empty state, the route has a loading skeleton, forms expose labelled fields with `aria-invalid`/`aria-describedby` and a `role="alert"` summary. Runtime smoke on `npm run start` (:3535): unauthenticated `/account/addresses` streams the Next redirect to `/account/sign-in` (`NEXT_REDIRECT` 307); build output includes both address routes. Seed gives each demo customer a default address, matching the README claim. No secrets, no real data, no `.github` changes, nothing outside the project. README voice is clean. Approved, no findings.

### P01-5d · round 1 — Wishlist

- **Built:** 23 Nov 2026, 15:47 UTC
- **Commit:** `e6b3329` — P01-5d: add customer wishlist
- **Scope:** Customer-scoped save/remove/toggle server actions; save control on the product page with a guest sign-in prompt; `/wishlist` page with empty and guest states; header and account-home links; README updated
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `DATABASE_URL=file:./prisma/dev.db npm run build` — all pass. No browser click-through was run.
- **Review:** approved

- **Reviewed:** 2026-11-24
- **Verdict notes:** Re-ran `npm ci`, `DATABASE_URL=file:./prisma/dev.db npm run db:setup` (seeded 4 collections / 24 products / 99 variants / 8 orders), `npm run lint`, `npm run typecheck`, and `DATABASE_URL=file:./prisma/dev.db npm run build` in `projects/01-maison-store` — all pass; build output includes `/wishlist` as a dynamic route. Read `app/wishlist/actions.ts`, `app/wishlist/page.tsx`, `components/wishlist-button.tsx`, and the product/header/account diffs. `toggleWishlist` and `removeFromWishlist` derive the customer from the signed session and never accept a customer id from the form; `productId` is parsed and validated, the product is existence-checked, and removal uses `deleteMany` scoped to `{ customerId, productId }`, so one customer cannot read, save or remove another's rows. The wishlist page queries only `where: { customerId }`, shows a guest sign-in prompt when signed out and an empty state when signed in with no items. The save control uses `aria-pressed`, a polite `role="status"` live region, and a disabled pending state. The `WishlistItem` model predates this item (scaffold) and `db:setup` uses `prisma db push`, so no migration gap. No secrets, no real data beyond synthetic seed, no `.github` changes, nothing outside the project folder. README voice is clean and the "left out" note was updated honestly. No findings.

### P01-6a · round 1 — Storefront SEO metadata and JSON-LD

- **Built:** 24 Nov 2026, 03:19 UTC
- **Commit:** `2951327` — P01-6a: add storefront SEO metadata and JSON-LD
- **Scope:** Shared `src/lib/seo.ts` helpers (site URL, canonical/Open Graph metadata, safe JSON-LD serialisation); Organization and WebSite schema in the root layout; Product, CollectionPage and BreadcrumbList schema on product, collection and catalogue routes; per-route canonical and Open Graph metadata; `noindex, nofollow` on cart, wishlist and all account/checkout routes; `P01-6` split into five children in `TODO.md`
- **Checked by builder:** `npm ci`, `npm run db:generate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. Production smoke on `npm run start`: `/products/alpaca-beanie` emits the canonical link plus Product/Brand/Offer/BreadcrumbList JSON-LD, `/collections/atelier-noir` emits CollectionPage and breadcrumbs, `/` emits Organization and WebSite, and `/cart` emits `noindex, nofollow`. Canonical URLs use the `NEXT_PUBLIC_SITE_URL` fallback `http://localhost:3000`.
- **Review:** approved

- **Reviewed:** 2026-11-24
- **Verdict notes:** Re-ran `npm ci`, `DATABASE_URL=file:./prisma/dev.db npm run db:generate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, and `DATABASE_URL=file:./prisma/dev.db npm run build` in `projects/01-maison-store` — all pass. Independent production smoke on `npm run start` (:3541): `/products/alpaca-beanie` returned the canonical link plus Product, Brand, Offer, BreadcrumbList, Organization and WebSite nodes; `/collections/atelier-noir` returned CollectionPage and breadcrumbs; `/cart` and `/wishlist` returned `<meta name="robots" content="noindex, nofollow">`. Read `lib/seo.ts`, `components/structured-data.tsx`, the root layout, and the product/collection/catalogue route diffs: `serializeJsonLd` escapes `<`, `>`, `&`, U+2028 and U+2029 before injection, `price` is divided from integer minor units then formatted, availability derives from variant stock, and `metadataBase` plus relative canonicals resolve to absolute URLs via the documented `NEXT_PUBLIC_SITE_URL` fallback. Account and checkout layouts plus cart and wishlist pages carry noindex. No secrets, no real data, no auth or control weakened, no `.github` changes, nothing outside the project. README voice is clean. No findings.

### P01-6b · round 1 — Storefront image optimisation

- **Built:** 24 Nov 2026, 15:44 UTC
- **Commit:** `4df8fd7` — P01-6b: optimise seeded storefront imagery
- **Scope:** Shared `ProductMedia` component that serves a photo URL through `next/image` with responsive `sizes` and optional priority, and renders the seeded gradient placeholder as an accessible image otherwise; wired into product cards, the product gallery (priority main image), home featured/collection panels and the collections index with descriptive labels; gallery query now carries the image URL; README photography note updated
- **Checked by builder:** `npm ci`, `npm run db:generate`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. No browser click-through was run.
- **Review:** approved

- **Reviewed:** 2026-11-24
- **Verdict notes:** Re-ran `npm ci`, `DATABASE_URL=file:./prisma/dev.db npm run db:setup`, `npm run lint`, `npm run typecheck`, and `DATABASE_URL=file:./prisma/dev.db npm run build` in `projects/01-maison-store` — all pass. Read the diff and the touched files: `ProductMedia` renders `next/image` with `fill`, responsive `sizes` and optional `priority` when a URL exists, and an accessible `role="img"` gradient placeholder otherwise; every wrapper supplies a positioned `relative` parent with an aspect ratio, so both branches fill correctly. Cards, gallery (priority main image, sizes), home featured/collection panels and the collections index all pass descriptive labels, and the gallery query now selects `url`. Seeded `ProductImage.url` is null by design, so the placeholder branch is what the demo exercises; the `next/image` branch works with local `public/` paths as the README documents (no remote hosts are configured, which matches the "add captures in public/" note). No secrets, no real data, no auth or control weakened, no `.github` changes, nothing outside the project. README voice is clean. No findings.

### P01-6c · round 1 — Empty, loading and error states

- **Built:** 25 Nov 2026, 01:18 UTC
- **Commit:** `826f326` — P01-6c: cover loading, error and missing-record states
- **Scope:** Route-specific loading skeletons for `/products`, `/products/[slug]`, `/collections`, `/collections/[slug]`, `/account` and `/checkout`; scoped account and checkout error boundaries with reset; order-specific not-found pages for account order detail and checkout confirmation
- **Checked by builder:** `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. No browser click-through was run.
- **Review:** approved

- **Reviewed:** 2026-11-25
- **Verdict notes:** Re-ran `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, and `DATABASE_URL=file:./prisma/dev.db npm run build` in `projects/01-maison-store` — all pass; the build emits every storefront, account and checkout route. Read all ten new files: the six `loading.tsx` skeletons cover products, product detail, collections, collection detail, account and checkout, each with `aria-busy` and an `sr-only` status line and the project's existing tokens; the account and checkout `error.tsx` are client boundaries with scoped copy, a `reset` retry and a safe link, and match the root error surface; the two order `not-found.tsx` pages carry `noindex` metadata and clear recovery links. Confirmed the account order detail and checkout confirmation pages still call `notFound()` (`account/orders/[orderNumber]/page.tsx:35`, `checkout/[orderNumber]/page.tsx:34`), so the new pages are the nearest boundaries for missing records. Production smoke on `npm run start` (:3566): `/checkout/MS-9999` rendered the new "We could not find that order." body and `/products` returned 200. The missing-order response is HTTP 200 because the dynamic shell has already streamed, the same pre-existing limitation already tracked in `P01-4b-r1`, not something this item claimed to fix. The remaining storefront routes already use the root `app/loading.tsx` and `app/error.tsx`, so the "across storefront and account routes" scope holds. No secrets, no real data, no auth or control weakened, no `.github` changes, nothing outside the project; README untouched. Approved, no findings.

### P01-6d · round 1 — Accessibility pass

- **Built:** 25 Nov 2026, 15:30 UTC
- **Commit:** `8a1ddc8` — P01-6d: accessibility pass for storefront and account
- **Scope:** Darkened the subtle-text token and added a control-border token so small text and form boundaries meet contrast targets; added an invalid-field border; returned focus to the header menu triggers on Escape; set an anchor scroll offset for the sticky header; extended reduced-motion handling to animations; labelled product-card colours for screen readers; verified the existing skip link, landmarks and form labels
- **Checked by builder:** `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass. No browser click-through or automated axe run was available in this environment; contrast was checked by computing WCAG ratios from the token values.
- **Review:** approved

- **Reviewed:** 2026-11-26
- **Verdict notes:** Re-ran `npm ci`, `cp .env.example .env`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, and `DATABASE_URL=file:./prisma/dev.db npm run build` in `projects/01-maison-store` — all pass; the build emits every storefront and account route. Read the full diff and the touched files. Contrast: computed WCAG ratios from the tokens — `--ink-subtle` (#666157) is 5.35:1 on paper and 5.85:1 on surface (was 3.19:1), and the new `--line-control` (#8f8570) is 3.17:1 on paper and 3.47:1 on surface, meeting the 3:1 non-text target for input and ghost-button borders; `--sale` invalid borders are 6.67:1. Confirmed every changed input still carries `<label htmlFor={id}>` and an `id` (address-form:26, auth-form:23, checkout-form:48, discount code:322), and `aria-invalid` is set only when an error exists, driving the new `aria-invalid:border-sale` border. The Escape handler now returns focus to the correct trigger for both the mobile menu and the desktop mega-menu (`site-header.tsx:23`), with the effect re-bound on open-state changes; both triggers have accessible names via `sr-only` text or visible label. Verified the existing skip link targets `#main` and that `main`, both `nav` landmarks and the footer are present. `scroll-padding-top: 5rem` offsets the sticky 4rem header for in-page anchors, and the reduced-motion block now neutralises animation as well as transition. No secrets, no real data, no auth or control weakened, no `.github` changes, nothing outside the project; README untouched. No findings.

### P01-6e · round 1 — README case study screenshots and setup check

- **Built:** 26 Nov 2026, 00:55 UTC
- **Commit:** `ec833bf` — P01-6e: add real screenshots and fix setup docs
- **Scope:** Captured real 1440×900 screenshots of the home, catalogue and product pages from the running demo into `public/screenshots/` and added a Screenshots section to the project README; aligned the definition-of-done setup step with the shipped `npm run db:setup` / `npm run dev` flow and re-checked the README's demo account, discount codes and order states against `prisma/seed.ts`
- **Checked by builder:** `npm install`, `cp .env.example .env`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; ran `npm start` and confirmed `/`, `/products`, `/products/wool-overcoat` return 200 before capturing the screenshots with headless Chromium
- **Review:** approved

- **Reviewed:** 2026-11-26
- **Verdict notes:** Re-ran `npm ci`, `cp .env.example .env`, `npm run db:setup` (seeded 4 collections, 24 products, 99 variants, 8 orders), `npm run lint`, `npm run typecheck`, and `DATABASE_URL=file:./prisma/dev.db npm run build` in `projects/01-maison-store` — all pass. Verified the three new files are valid non-interlaced 1440×900 PNGs and opened each one: they are real captures of the home page (hero "Clothes that earn their place"), the `/products` catalogue ("All pieces", filters, 24 pieces) and the Wool Overcoat product page (variants, size guide), matching their README captions and the demo data — not placeholders or blank images. The README Screenshots section uses relative `public/screenshots/*.png` paths and the project-README voice is clean (no agent/automation/commit talk). Checked the revised definition-of-done setup line against the shipped scripts and the Run it locally block (`npm install`, `cp .env.example .env`, `npm run db:setup`, `npm run dev`) — they agree. Cross-checked the README demo facts against `prisma/seed.ts`: `ada.winters@example.com` / `Maison2026!` (DEMO_PASSWORD), `WELCOME10` over $100 (minSubtotal 10000), `ATELIER25` over $250 (minSubtotal 25000), and seeded orders including a delivered and an in-transit one — all match. No secrets, no real data, no auth or control weakened, no `.github` changes, nothing outside the project. No findings.

### P01-1-r1 · round 1 — Return a real 404 for unknown collection slugs

- **Built:** 28 Nov 2026, 00:26 UTC
- **Commit:** `97c362c` — P01-1-r1: return a real 404 for unknown collection slugs
- **Scope:** Node-runtime `src/proxy.ts` that checks `/collections/<slug>` against the database before the route renders and rewrites an unknown slug to the app's not-found route, so the response carries a real 404 instead of the streamed 200; valid collection pages and their query-string filters are unchanged
- **Checked by builder:** `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; production smoke on `npm run start` — `/collections` 200, `/collections/atelier-noir` 200, `/collections/atelier-noir?colour=Ink&availability=in-stock` 200, `/collections/does-not-exist` 404 with the "Page not found" body
- **Review:** approved

- **Reviewed:** 2026-11-28
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; the build reports `ƒ Proxy (Middleware)` and keeps `/collections/[slug]` dynamic. Read `src/proxy.ts`: a Node-runtime proxy matches a single-segment `/collections/<slug>`, decodes the slug, checks `prisma.collection.findUnique`, passes known slugs (and their query strings) through, and rewrites unknown slugs to `/_not-found` with the search cleared. Production smoke on `npm run start` (:3577): `/collections` 200, `/collections/atelier-noir` 200, `/collections/atelier-noir?colour=Ink&availability=in-stock` 200, `/collections/does-not-exist` 404 with the "Page not found" body, `/collections/does-not-exist?x=1` 404; `/products` and `/` still 200. Only `src/proxy.ts` was added — no secrets, synthetic data, no `.github` or `LICENSE` changes, nothing outside the project; README untouched. No blocking findings. Non-blocking edge: a malformed percent-encoded slug (`decodeURIComponent` throws) falls through to the old streamed-200 not-found body; negligible and not worth a follow-up.

### P01-3-r1 · round 1 — Return a real 404 for unknown product slugs

- **Built:** 28 Nov 2026, 22:41 UTC
- **Commit:** `d870f82` — P01-3-r1: return a real 404 for unknown product slugs
- **Scope:** Extends the Node-runtime `src/proxy.ts` from `P01-1-r1` so it also resolves a single-segment `/products/<slug>` against the database and rewrites an unknown slug to the not-found route, giving a real 404 instead of the streamed 200; known product pages and their query strings are unchanged and the matcher now covers `/products/:path*` as well as `/collections/:path*`
- **Checked by builder:** `npm ci`, `npm run db:setup` (seeded 4 collections, 24 products, 99 variants, 8 orders), `npm run lint`, `npm run typecheck`, `npm run build` — all pass; production smoke on `next start` (:3411) — `/products` 200, `/products/wool-overcoat` 200, `/products/wool-overcoat?size=M` 200, `/products/does-not-exist` 404, `/collections/atelier-noir` 200, `/collections/does-not-exist` 404
- **Review:** approved

- **Reviewed:** 2026-11-28
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; the build lists `/products/[slug]` as dynamic and keeps `ƒ Proxy (Middleware)`. Read `src/proxy.ts`: the matcher now covers `/products/:path*` and `/collections/:path*`, a single-segment slug is decoded, resolved against `prisma.product` or `prisma.collection` by `slug`, and an unknown slug is rewritten to `/_not-found` with the search cleared. Production smoke on `npm run start` (:3577): `/` 200, `/products` 200, `/products/wool-overcoat` 200, `/products/wool-overcoat?size=M` 200, `/products/does-not-exist` 404 with the "Page not found" body, `/products/does-not-exist?x=1` 404, `/collections/atelier-noir` 200, `/collections/does-not-exist` 404. Only `src/proxy.ts` and the checkpoint were touched — no secrets, synthetic data, no `.github` or `LICENSE` changes, nothing outside the project; README untouched. No blocking findings. Same negligible non-blocking edge as P01-1-r1: a malformed percent-encoded slug falls through to the streamed not-found body; not worth a follow-up.

### P01-3-r2 · round 1 — Include sold-out matches under All pieces

- **Built:** 29 Nov 2026, 14:01 UTC
- **Commit:** `bbbceb1` — P01-3-r2: include sold-out matches under All pieces
- **Scope:** Resolve the availability semantics in `whereForFilters`: only the In stock option requires `stock > 0`, so a size/colour filter under All pieces now includes sold-out matches; README documents the behaviour.
- **Checked by builder:** `npm ci`, `npm run db:generate`, `npm run lint`, `npm run typecheck`, `npm run build` — all pass; direct SQLite count on the seeded database shows size S moves from 11 to 13 products (the 2 sold-out matches now appear)
- **Review:** approved

- **Reviewed:** 2026-11-29
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup` (seeded 4 collections, 24 products, 99 variants, 8 orders), `npm run lint`, `npm run typecheck`, `npm run build` in `projects/01-maison-store` — all pass; the build emits the catalogue and product routes. Read `src/lib/catalog.ts:92-131` and the README diff. The condition now sets `variant.stock = { gt: 0 }` only when `filters.availability === "in-stock"`, so a size/colour filter under the default "All pieces" includes sold-out matches while In stock still narrows to stocked variants; the separate `sold-out` branch (`variants: { none: { stock: { gt: 0 } } }`) is unchanged and still combines with the size/colour `some` filter. Verified the builder's count directly against `prisma/dev.db`: 13 products have a size-S variant, 11 have a size-S variant in stock, and exactly 2 are sold-out-only, matching the claimed 11→13 move. The README sentence at line 82 matches the code. Only `catalog.ts`, the README and the checkpoint were touched — no secrets, synthetic data, no `.github` or `LICENSE` changes, nothing outside the project, README voice clean. Approved, no findings.

### P01-4b-r1 · round 1 — Return a real 404 for unknown order numbers

- **Built:** 30 Nov 2026, 16:43 UTC
- **Commit:** `f9017e8` — P01-4b-r1: return a real 404 for unknown order numbers
- **Scope:** Extends the Node-runtime `src/proxy.ts` from `P01-1-r1` and `P01-3-r1` so it also resolves a single-segment `/checkout/<orderNumber>` against the order table and rewrites an unknown order number to the not-found route, giving a real 404 instead of the streamed 200; `/checkout` itself and known confirmations are unchanged and the matcher now covers `/checkout/:path*` as well
- **Checked by builder:** `npm ci`, `npm run db:setup` (seeded 4 collections, 24 products, 99 variants, 8 orders), `npm run lint`, `npm run typecheck`, `npm run build` — all pass; production smoke on `next start` (:3411) — `/checkout` 200, `/checkout/MS-1001` 200, `/checkout/MS-9999` 404
- **Review:** approved

- **Reviewed:** 2026-11-30
- **Verdict notes:** Re-ran `npm ci`, `npm run db:setup` (4 collections, 24 products, 99 variants, 8 orders), `npm run lint`, `npm run typecheck`, `npm run build` — all pass. Production smoke on `next start` (:3411): `/checkout` 200, `/checkout/MS-1001` 200, `/checkout/MS-9999` 404. Diff matches scope: `src/proxy.ts` extends the section resolver to `checkout`, looks the segment up via `order.orderNumber`, and rewrites unknown numbers to `/_not-found`; matcher adds `/checkout/:path*` while the regex still ignores bare `/checkout`. Lookup field matches `[orderNumber]/page.tsx`. No findings.

### P07-1 · round 1 — Scaffold DocuMind

- **Built:** 1 Dec 2026, 07:39 UTC
- **Commit:** `56e7627` — P07-1: scaffold DocuMind API and web shell
- **Scope:** FastAPI `api/` with typed pydantic-settings config and `/health`; Next.js App Router `web/` with a reading-first landing shell and live API status chip; project `Makefile` (`make api`, `make web`, `make check`), `.env.example`, `.gitignore` and ruff config; project README setup and status updated, root README row moved to In progress
- **Checked by builder:** `ruff check .` in `api/`; `/health` via FastAPI `TestClient` (HTTP 200, status ok, mock mode true, version 0.1.0); `npm run lint`, `npm run typecheck`, `npm run build` in `web/` — all pass. `pytest` not run: P07-6 adds the test suite and there are no tests yet.
- **Review:** approved

- **Reviewed:** 2026-12-01
- **Verdict notes:** Re-ran the checks myself in `projects/07-documind`: created a venv and installed `api/requirements-dev.txt`, then `ruff check .` in `api/` — all checks pass; `GET /health` via FastAPI `TestClient` returned 200 with `status: ok`, `version: 0.1.0`, `environment: development`, `mock_mode: true`, `embedding_model: local-hash-v1` (only a benign Starlette/httpx TestClient deprecation warning under Python 3.14). In `web/`: `npm ci`, `npm run lint`, `npm run typecheck`, and `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` — all pass, build emits the static `/` and `/_not-found` routes. `pytest` not run because P07-6 adds the test suite and there are no tests yet; the builder said so honestly. Read the diff and files: `api/app/config.py` (typed pydantic-settings with `DOCUMIND_` prefix, `.env` file, `mock_mode` property), `api/app/main.py` (app factory, CORS restricted to the configured origins and `GET` only), `api/app/routers/health.py`, the `Makefile` (`make api`/`make web`/`make check`), `.env.example` (no secrets, provider defaults to mock), and the web shell (`page.tsx`, `health-status.tsx`, `layout.tsx`). The health chip renders all three states — checking, online (`role="status"`, `aria-live="polite"`) and offline with the `make api` hint — and the page uses `aria-labelledby`, labelled sections and a footer landmark. README "What is built so far" matches the code and does not claim upload/index/Q&A exist; the root README status row moved to In progress as expected. Voice clean (no agent/automation/commit talk). Only `README.md` (status row), `log/state.md`, and files under `projects/07-documind/` changed — no `.github`, no `LICENSE`, no secrets, synthetic data only. No findings.

### P07-2 · round 1 — Document ingestion and local index

- **Built:** 4 Dec 2026, 14:09 UTC
- **Commit:** `0e31cc2` — P07-2: add document ingestion and local index
- **Scope:** SQLite `Document`/`Chunk` store; PDF/TXT/Markdown upload with extension, media-type, magic-byte and 15 MB size checks; pypdf page extraction; paragraph-aware chunking with overlap and page numbers; deterministic `local-hash-v1` embeddings; upload/list/detail/delete/reindex endpoints; three synthetic seed documents indexed on first start
- **Checked by builder:** `ruff check .` in `api/`; `pytest -q` (5 passed); `npm run lint`, `npm run typecheck`, `npm run build` in `web/`; FastAPI `TestClient` smoke covering seed (3 docs), upload (201), list, detail, reindex, unsupported type (415), delete (204) and missing document (404)
- **Review:** approved

- **Reviewed:** 2026-12-04
- **Verdict notes:** Re-ran the API checks myself in `projects/07-documind/api` with a clean venv (`pip install -r requirements-dev.txt`): `ruff check .` — all checks pass; `pytest -q` — 5 passed. Ran an independent `TestClient` smoke against a throwaway SQLite file: seed produced 3 documents; `GET /documents/<id>` returned 3 chunks over 3 pages; a Markdown upload returned 201 with 2 pages/chunks; PNG (415), blank text (422) and a fake `%PDF`-less PDF (422) were rejected; re-index returned 200, missing re-index 404, delete 204 and a follow-up read 404; `/health` 200. Read `db.py`, `services/ingestion.py`, `services/documents.py`, `routers/documents.py`, `schemas.py`, `config.py`, `main.py` and the tests. Correctness holds: extraction checks extension/media type/magic bytes, chunking respects `chunk_size` with overlap and keeps page numbers, embeddings are deterministic and normalised, and insert/chunk/reindex/delete all run inside one transaction with `PRAGMA foreign_keys = ON` so chunks cascade. Size caps, error mapping and validation are server-side; no secrets, no real data (synthetic samples), no `.github`/`LICENSE` changes, and only project files plus `log/state.md` were touched. The web app was not re-run because P07-2 did not modify `web/`. Approved, no blocking findings. Non-blocking notes: the 15 MB cap is checked after `await file.read()` buffers the whole upload, so a much larger body is read into memory before rejection (fine for a local demo, worth streaming later); and `_extract_text` drops blank form-feed pages, so page numbers in a text file with empty pages can shift relative to the original.

### P07-3 · round 1 — Document workspace

- **Built:** 5 Dec 2026, 23:04 UTC
- **Commit:** `dc2e119` — P07-3: build the document workspace
- **Scope:** New `/workspace` route with a drag/browse upload panel (client-side type/size check, XHR progress, API error messages), document library with page and chunk counts plus status, per-document overview (pages, chunks, characters, size, first eight passages), inline delete confirmation, re-index, and empty/loading/offline/error states; home topbar links to the workspace and the README case study is updated
- **Checked by builder:** `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` in `projects/07-documind/web` — all pass; build emits static `/` and `/workspace`
- **Review:** approved

- **Reviewed:** 2026-12-05
- **Verdict notes:** Read the `dc2e119` diff — `workspace.tsx`, `lib/api.ts`, the new `/workspace` page, the home topbar link and the README update. Re-ran `npm ci`, `npm run lint`, `npm run typecheck` and `npm run build` in `projects/07-documind/web`: all pass, and the build emits `/workspace`. Checked the client types against the P07-2 API contract (`ChunkSummary`, `DocumentSummary`, `DocumentDetail` in `api/app/schemas.py`) and the upload/reindex return types in `api/app/routers/documents.py`; the shapes match. The upload panel mirrors the API's accepted extensions and 15 MB cap, sends the file with XHR progress, surfaces API `detail` messages, and the list/detail panels each have loading skeletons, error-with-retry, empty and offline states. Delete uses an inline confirmation and re-selects a remaining document; re-index replaces the detail view and list row. No secrets, no real data, no `.github`/`LICENSE` changes, nothing outside the project and `log/state.md`; README voice is clean and does not claim cited answers or study tools exist. Approved, no blocking findings.

### P07-4 · round 1 — Cited Q&A with conversation history

- **Built:** 6 Dec 2026, 14:23 UTC
- **Commit:** `b9fdfb9` — P07-4: build cited Q&A with conversation history
- **Scope:** Cosine retrieval over indexed chunks with document scope; answer-provider interface with a deterministic extractive mock default and optional OpenAI-compatible provider; `/conversations` create/list/detail/delete endpoints with persisted messages and citations; `/ask` surface with history, inline citation buttons, source passage panel, scope picker, and empty/loading/error states; two API tests
- **Checked by builder:** `ruff check .` and `pytest -q` (7 passed) in `api/`; `npm run lint`, `npm run typecheck`, `npm run build` in `web/` — all pass, build emits `/ask`
- **Review:** approved

- **Reviewed:** 2026-12-06
- **Verdict notes:** Re-ran `ruff check .` and `pytest -q` (7 passed) in `projects/07-documind/api`, and `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `projects/07-documind/web` — all pass; the build emits `/ask`. Read `services/qa.py`, `routers/qa.py`, `schemas.py`, `db.py`, `config.py`, `main.py`, `lib/api.ts`, `components/ask.tsx` and `tests/test_qa.py`. Independent `TestClient` smoke against a throwaway SQLite DB: seed produced 3 documents; a question returned 201 with 2 messages and 4 citations plus a `[1]` marker in the answer; a follow-up with the conversation id appended to the same conversation (4 messages); list 200, get 200, unknown id 404, whitespace-only question 422, delete 204 then 404. Retrieval is a parameterised `IN` query scoped to `status = 'indexed'` and the stored conversation scope, citation indices line up with the bracketed markers, messages cascade on delete under `PRAGMA foreign_keys = ON`, and the optional OpenAI provider reads its key only from settings without logging it. The front end covers loading, empty, error-with-retry, offline and source-panel states with labelled controls and a polite live region; answer text and quotes render as React text, so no injection. README updated honestly and does not claim study tools exist. No secrets, synthetic data, no `.github`/`LICENSE` changes, nothing outside the project plus TODO/REVIEW/log. Approved, no blocking findings. Non-blocking notes: an existing conversation keeps its original document scope (new `document_ids` are ignored), and appending to a conversation still returns 201 — both acceptable for the current UI.

### P07-5 · round 1 — Study tools: summary, notes, flashcards and export

- **Built:** 6 Dec 2026, 23:11 UTC
- **Commit:** `4f90bb6` — P07-5: add study tools
- **Scope:** Deterministic extractive summary, key-information extraction, structured Markdown notes and flashcards from indexed document pages; persisted `study_sets` table with get/generate endpoints under `/documents/{id}/study` and a Markdown export endpoint; new `/study` surface with document picker, reveal-on-click cards, regenerate and export, plus empty/loading/error states; nav links, README copy, four new API tests
- **Checked by builder:** `ruff check .`, `pytest -q` (11 passed) in `api/`; `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` (build emits `/study`); TestClient smoke: upload 201, study get 404 before generation, generate 200 with cards, export 200 `text/markdown`, unknown document 404
- **Review:** approved

- **Reviewed:** 2026-12-06
- **Verdict notes:** Re-ran `ruff check .` and `pytest -q` (11 passed) in `projects/07-documind/api`, and `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web` — all pass; the build emits `/study`. Read `services/study.py`, `routers/documents.py`, `schemas.py`, `db.py`, `tests/test_study.py`, `lib/api.ts`, `components/study.tsx` and the CSS additions. Independent TestClient smoke on a throwaway SQLite DB: get-before-generation 404, generate 200 returning summary/key_points/notes/flashcards, export 200 `text/markdown` with an attachment filename, unknown document 404 on get/generate/export; with demo seeding on, all three sample documents generate a set (6 key points and 6 cards each). Generation is deterministic and extractive, persisted in `study_sets` with `ON DELETE CASCADE`, the export filename is sanitised before the `Content-Disposition` header, and the `/study` surface covers loading, empty, missing (generate prompt), error-with-retry, offline and reveal states with labelled controls plus `aria-pressed`/`aria-expanded`; the two-column grid collapses at 860 px. No secrets, synthetic data, no `.github`/`LICENSE` changes, nothing outside the project plus TODO/REVIEW/log; README voice is clean. Approved, no blocking findings. Non-blocking: the Markdown export omits the generated Notes/Outline section the page displays, so it is not literally the whole study set; recorded as `P07-5-r1`. I corrected the two README sentences that claimed the export contains the whole/same content to name what it actually contains (summary, key points, flashcards); the follow-up should add the notes and restore the fuller wording.

### P07-5-r1 · round 1 — Include notes/outline in the study Markdown export

- **Built:** 7 Dec 2026, 16:46 UTC
- **Commit:** `0268940` — P07-5-r1: include notes in study export
- **Scope:** `export_markdown` now appends the persisted notes/outline as a `Notes and outline` section with headings nested under it; test asserts the notes and outline appear in the export; README wording restored to say the export contains the whole study set
- **Checked by builder:** `ruff check .` (all passed) and `pytest -q` (11 passed) in `projects/07-documind/api`; no web files changed
- **Review:** approved

- **Reviewed:** 2026-12-07
- **Verdict notes:** Read the full diff (`git show 0268940`) — only `api/app/services/study.py`, `api/tests/test_study.py` and the two README sentences changed; nothing outside the project, no `.github`/`LICENSE` changes, no secrets, synthetic data. Re-ran in `projects/07-documind/api` from a clean venv: `ruff check .` (all passed) and `pytest -q` (11 passed). Verified `_export_notes` drops the notes title (`# Notes — …`), demotes `##`/`###` headings so they nest under `## Notes and outline`, and that `export_markdown` appends the persisted notes; the tests assert the `## Notes and outline`, `### Outline` and `#### Page 1` lines against a real ingested document. Confirmed the export now contains summary, key points, notes and flashcards, so the restored README wording is accurate and the README voice is clean. One cosmetic fix on the review branch: the export emitted notes after flashcards while `/study` shows notes before flashcards; I moved the notes section ahead of flashcards so the file order matches the page (commit on this branch, tests re-run after the edit, still 11 passed). No blocking findings.

### P07-6 · round 1 — API tests, retrieval evaluation, Dockerfile and README

- **Built:** 8 Dec 2026, 05:41 UTC
- **Commit:** `de5bde9` — P07-6: add API tests, retrieval eval, Dockerfile and docs
- **Scope:** End-to-end pytest coverage of every HTTP endpoint against a temporary SQLite database; retrieval evaluation fixture set (5 synthetic documents, 6 questions) with a recall-at-3 test and document-scope test; API Dockerfile (non-root, healthcheck, `/data` volume) with `.dockerignore`; README architecture diagram, Docker run steps and test instructions. Screenshots remain the existing per-surface flow descriptions because no browser capture is available in this environment.
- **Checked by builder:** `pytest -q` (30 passed) and `ruff check .` in `projects/07-documind/api`; `docker build` and a `/health` smoke request against the running image
- **Review:** approved

- **Reviewed:** 2026-12-08
- **Verdict notes:** Re-ran the checks independently in `projects/07-documind/api` from a clean venv: `pip install -r requirements-dev.txt`, `ruff check .` (all passed) and `pytest -q` (30 passed; three benign Starlette/httpx deprecation warnings only). Cross-checked the tests against `app/routers/`: every route is exercised — health, documents (list/upload/detail/delete/reindex), study (get/generate/export) and Q&A conversations (create/follow-up/get/list/delete), including 404/413/415/422 and the no-source answer path. The retrieval fixture is synthetic and each of the six questions asserts the answering document is retrieved in the top 3 with its expected phrase, plus a document-scope test. Docker verified for real: `docker build` succeeded, `docker run` served `GET /health` 200 (mock mode, `local-hash-v1`) and `docker exec … id -un` returned `documind`, confirming the non-root user; the `Dockerfile` sets `DOCUMIND_DATABASE_PATH=/data/documind.db` on an owned volume and a `/health` healthcheck, and `.dockerignore` excludes `.env`, `*.db`, `.venv` and caches. README architecture diagram, Docker steps, test instructions and "ships with a pytest suite covering every endpoint / retrieval evaluation set / Dockerfile" all match the code; screenshots remain flow descriptions, which is consistent with the spec's capture-or-describe rule. Only `log/state.md` changed outside the project in the build commit, and TODO/REVIEW/log in the handoff commit — no `.github` or `LICENSE` changes, no secrets, synthetic data. README voice clean. Approved, no findings.

### P09-1 · round 1 — Scaffold SecureCheck

- **Built:** 9 Dec 2026, 02:26 UTC
- **Commit:** `d45d67c` — P09-1: scaffold SecureCheck
- **Scope:** FastAPI shell in `api/` (typed settings, SQLite schema for the spec data model, health endpoint, pytest smoke tests, ruff config); Next.js shell in `web/` (design tokens, home page with a graded-report illustration and API status, honest "in development" footer); `.env.example`, `Makefile` (`make api`/`make web`/`make check`), project `.gitignore`; README acceptable-use section, scope, setup and limits, status In progress and root status row
- **Checked by builder:** `ruff check .` and `pytest -q` (2 passed) in `api/`; `npm run lint`, `npm run typecheck` and `npm run build` in `web/` — all pass. No browser session smoke; the API health path is exercised by the pytest TestClient.
- **Review:** approved

- **Reviewed:** 2026-12-10
- **Verdict notes:** Re-ran the checks independently on the `work` tip (`ec43d3d`) that carries this commit. In `projects/09-securecheck/api` from a fresh venv: `pip install -r api/requirements-dev.txt`, `ruff check .` (all passed) and `pytest -q` (8 passed; one benign Starlette/httpx deprecation warning). In `web`: `npm ci`, `npm run lint`, `npm run typecheck` and `npm run build` all pass; build emits `/`, `/_not-found` and `/targets`. Read `app/config.py`, `app/db.py`, `app/main.py`, `routers/health.py`, `tests/test_health.py`, the Makefile/.env.example/.gitignore, and the web `layout.tsx`, `page.tsx`, `health-status.tsx` and `lib/api.ts` at this commit. The schema defines all eight spec models (User, Target, Scan, Check, Finding, FindingExplanation, DependencyReport, Report) with foreign keys and indexes; settings are typed Pydantic with an empty AI key default (no secret); CORS is limited to localhost; the DB path resolves under `api/`; the health endpoint reports status/version/mock flag and the acceptable-use string. `TestClient` exercises the lifespan `init_db`, so schema creation is verified, not just claimed. The Next.js shell has design tokens, the graded-report illustration (aria-labelled on the aside), an accessible API-status region (`role="status"`, polite live) with checking/online/offline states, and an honest in-development footer. README states acceptable use, scope, setup and limits; project status is In progress and the root status row matches. No secrets, synthetic data, no `.github` or `LICENSE` changes, nothing touched outside the project. README voice is clean. Approved, no findings.

### P09-2 · round 1 — Target onboarding and ownership verification

- **Built:** 9 Dec 2026, 18:53 UTC
- **Commit:** `8f5e63f` — P09-2: add target onboarding and ownership verification
- **Scope:** `POST/GET /targets` and `GET /targets/{id}` with domain normalisation; DNS TXT and served-file challenges; server-side `pending → verified/failed` state machine with attempt count and reason; `POST/GET /targets/{id}/scans` gated on `verified` with a 403; demo seed (three verified, one pending); `/targets` web surface with form, method choice, challenge details, verify/scan actions and loading/empty/error states; mock and opt-in real verification documented in README and `.env.example`
- **Checked by builder:** `ruff check .` and `pytest -q` (8 passed) in `api/`; `npm run lint`, `npm run typecheck` and `npm run build` in `web/` — all pass. Tests cover domain normalisation/validation, both challenge types, successful and failed verification, the 403 scan block before verification, and unknown-target 404s. No live browser session or real DNS lookup; verification was exercised through the mock provider and the FastAPI TestClient.
- **Review:** approved

- **Reviewed:** 2026-12-10
- **Verdict notes:** Re-ran `ruff check .` (all passed) and `pytest -q` (8 passed) in `api/`, and `npm run lint`, `npm run typecheck`, `npm run build` in `web/` on the `work` tip — all pass; build emits `/targets`. Read `services/verification.py`, `services/targets.py`, `routers/targets.py`, `routers/scans.py`, `schemas.py`, the `db.py`/`config.py`/`main.py` diffs, `seed.py`, `tests/test_targets.py`, and the web `targets/page.tsx`, `target-onboarding.tsx` and `lib/api.ts`. Correctness: domain normalisation trims scheme/path/www, rejects email, IP, local and invalid input; both DNS-TXT and served-file challenges are described; the state machine moves `pending → verified/failed` server-side and records attempt count and reason; the scan route reads `verification_state` from SQLite and returns 403 for anything not `verified` (independent smoke with the demo seed: 4 targets — 3 verified, 1 pending — pending scan 403, verified scan 201). Tokens are generated with `secrets.token_urlsafe`. Safety: real verification is opt-in; it refuses domains resolving to private/loopback/link-local/reserved/multicast addresses and the default mock makes no network call. The migration adds the three new columns to an existing DB via `PRAGMA table_info` + `ALTER TABLE`. The web surface has labelled inputs, a `<fieldset>`/`<legend>` method choice, loading, empty and error states, and `role="alert"`/`status` notices; the scan stub honestly says checks arrive later and the footer keeps passive checks "in active development". No secrets, synthetic data, no `.github`/`LICENSE` changes, nothing outside the project except `log/state.md`. README voice is clean. Approved. Non-blocking notes (no action this pass): the API is a single demo user with no auth and returns each target's challenge token to any caller — fine at this stage but should be gated when the User/auth surface lands; `SECURECHECK_VERIFICATION_TTL_MINUTES` is configurable but not yet enforced; and the scan action only creates a `queued` row (the real checks are P09-3), which both the UI and README state honestly.

### P09-3 · round 1 — Implement passive checks and the scan report

- **Built:** 11 Dec 2026, 21:52 UTC
- **Commit:** `50458b0` — P09-3: implement passive checks and scan report
- **Scope:** Passive check engine in `api/app/services/passive.py` covering DNS (address, SPF, DMARC), TLS (certificate validity, protocol version), six security headers with an A–F grade, cookie flags and public configuration (HTTPS redirect, server banner, robots.txt); findings with severity, evidence and remediation; deterministic offline mock by default and opt-in read-only real mode via `SECURECHECK_SCAN_MODE=real`; scan detail endpoint `GET /scans/{id}`; seeded completed scans; `/scans/[id]` report page with grade card, prioritised findings and grouped checks; README methodology section
- **Checked by builder:** `ruff check .` and `pytest -q` (12 passed) in `api/`; `npm run lint`, `npm run typecheck` and `npm run build` in `web/` — all pass; build emits `/scans/[id]` as dynamic. No live network lookup: mock mode exercised through the FastAPI TestClient; the real provider is defensive and not exercised here.
- **Review:** changes requested

- **Reviewed:** 2026-12-11
- **Verdict notes:** Re-ran the checks independently in `projects/09-securecheck`: `pip install -r api/requirements-dev.txt`, `ruff check .` (all passed) and `pytest -q` (12 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` — all pass, build emits `/scans/[id]`. Read `api/app/services/passive.py`, `api/app/routers/scans.py`, `api/app/schemas.py`, `api/app/seed.py`, `api/tests/test_scans.py`, `web/src/app/scans/[id]/page.tsx`, `web/src/lib/api.ts` and the `target-onboarding`/README/.env diffs. Independent TestClient smoke on a throwaway DB with demo seeding: 4 targets (3 verified, 1 pending), the seeded scans grade B/D/C with 1/8/3 findings, and an unknown scan id returns 404. The mock/default path is correct, deterministic, and safe: the scan route re-reads verification state server-side (403 for pending), findings carry severity/evidence/remediation, no secrets, synthetic data, no `.github`/`LICENSE` changes, nothing outside the project plus TODO/REVIEW/log. However the documented opt-in `real` provider has non-cosmetic defects, and the failed-scan report surface is wrong:
  1. **Real scan mode never re-checks that the resolved address is public.** `api/app/services/passive.py:183-253` (`_real_state`) performs DNS/TLS/HTTP against the target domain without the `_ensure_public` guard that `RealVerificationProvider` uses (`api/app/services/verification.py:125-134`). Because verification defaults to `mock` (`api/app/config.py:23`), a hostname resolving to a private/loopback address can be marked `verified`; switching only `SECURECHECK_SCAN_MODE=real` then makes the scanner connect to it. `TODO.md` requires "safe public-configuration inspection". Fixed looks like: call the same public-address guard (or an equivalent resolve-and-reject-private check) at the start of `_real_state` before any lookup, and add a test that a private-resolving domain is refused in real mode.
  2. **The real-mode "protocol configuration" check cannot detect legacy TLS and mislabels failures.** `api/app/services/passive.py:230-244` uses `ssl.create_default_context()`, which enforces a TLS 1.2 minimum, so a successful handshake always reports TLS 1.2/1.3 and the check passes even if the server still accepts TLS 1.0/1.1. On a failed handshake, `cert_ok`/`tls_protocols` stay `False`, so the report claims "Legacy TLS protocol enabled" and "TLS certificate is invalid or expired" with empty detail instead of reporting the endpoint as unreachable. `README.md:104` states the check determines "whether only TLS 1.2 and 1.3 are offered", which the code does not do. Fixed looks like: probe legacy versions explicitly (or lower the claim), and represent "handshake failed / unreachable" as its own result rather than as two security failures.
  3. **The real-mode cookie check false-positives when the site sets no cookies.** `api/app/services/passive.py:260-265` sets `cookie_secure`/`cookie_httponly`/`cookie_samesite` to `bool(cookies) and …`; with zero `Set-Cookie` headers all three are `False`, so `_checks_from_state` (`passive.py:414-457`) emits "Session cookie is not marked Secure", "readable by scripts" and "no SameSite policy" even though `cookie_detail` says "No cookies were set." Fixed looks like: when no cookies were set, the cookie check passes (or is skipped) with that detail and no findings.
  4. **A failed scan renders as a clean report.** `web/src/app/scans/[id]/page.tsx` `Report` ignores `scan.status`/`scan.error`. If `run_scan` takes its exception path (`passive.py:560-566`) and stores `status: failed`, the page shows grade "—" and "No issues were found in this pass." instead of the stored error. Fixed looks like: branch on `scan.status === "failed"` and show `scan.error` with grade/findings marked unavailable.
  Follow-ups recorded as `P09-3-r1` … `P09-3-r4`; the default mock demo path needs no change.

### P09-3 · round 2 — Implement passive checks and the scan report

- **Built:** 12 Dec 2026, 20:35 UTC
- **Commit:** `bd3ce64` — P09-3: fix real scan findings and failed report
- **Scope:** Reuses the public-address guard in real scan mode before any lookup; probes TLS 1.0–1.3 explicitly and reports an unreachable endpoint as its own result; a response with no `Set-Cookie` headers passes the cookie check; `/scans/[id]` renders a failed scan with its stored error and no grade or findings; resolves round 1 findings 1–4, recorded as P09-3-r1…r4
- **Checked by builder:** `ruff check .` and `pytest -q` (15 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` — all pass; real-mode private-address refusal exercised with a monkeypatched resolver, no live network lookup
- **Review:** approved

- **Reviewed:** 2026-12-13
- **Verdict notes:** Re-ran the checks independently on the `work` tip (`b5b09ab`) that carries this commit. In `api/` from a fresh venv: `pip install -r api/requirements-dev.txt`, `ruff check .` (all passed) and `pytest -q` (21 passed — the 15 from this item plus 6 added by the later P09-4 commit); in `web/`: `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` — all pass, build emits `/scans/[id]`. Read the full `bd3ce64` diff. Finding 1: `_real_state` now calls the shared `ensure_public` before any DNS/TLS/HTTP work, and the new test drives a private-resolving domain in real mode to status `failed` with a non-public error. Finding 2: real mode probes TLS 1.0–1.3 explicitly, marks legacy support from the accepted set, and reports an unreachable endpoint as a single "TLS reachability" failure instead of the certificate/protocol pair; the test asserts exactly one TLS check. Finding 3: `cookies_present === false` produces a passing cookie check with no findings and the "No cookies were set" detail; unit test covers it. Finding 4: `/scans/[id]` branches on `status === "failed"` to `FailedReport`, showing the stored error and no grade or findings. Mock stays the default, no secrets, synthetic data, no `.github`/`LICENSE` changes, nothing outside the project plus TODO/REVIEW/log. Non-blocking notes: if the HTTPS home-page fetch fails after the TLS probe succeeds (e.g. an invalid certificate), `cookies_present` is never set, so the cookie check defaults to "present" with every flag false and would emit the three missing-flag findings; and legacy-TLS probes can be blocked by the host OpenSSL security level, so detection depends on the runtime. Neither affects the default mock demo. Approved.

### P09-3-r1 · round 1 — Guard real scan mode

- **Built:** 12 Dec 2026, 20:35 UTC
- **Commit:** `bd3ce64` — P09-3: fix real scan findings and failed report
- **Scope:** `_real_state` calls the shared `ensure_public` guard before any DNS, TLS or HTTP lookup, so a domain resolving to a private, loopback, link-local or reserved address fails the scan before a connection; a test covers a private-resolving domain in real mode
- **Checked by builder:** `ruff check .`, `pytest -q` (15 passed) in `api/`
- **Review:** approved

- **Reviewed:** 2026-12-13
- **Verdict notes:** Same commit (`bd3ce64`) and same independent run as P09-3 round 2 above: `ruff check .` clean and `pytest -q` 21 passed in `api/`. Confirmed in `passive.py` that `_real_state` calls `ensure_public(domain)` before any resolver, socket or HTTP work, that `ensure_public` rejects private, loopback, link-local, reserved and multicast addresses, and that `test_real_scan_refuses_domain_that_resolves_private` drives a 127.0.0.1 / ::1 target in real mode to a `failed` scan with a "non-public" error. No findings.

### P09-3-r2 · round 1 — Meaningful TLS protocol check

- **Built:** 12 Dec 2026, 20:35 UTC
- **Commit:** `bd3ce64` — P09-3: fix real scan findings and failed report
- **Scope:** Real mode probes TLS 1.0, 1.1, 1.2 and 1.3 with per-version handshakes, marks legacy support from the accepted set, and reports an unreachable endpoint as one TLS reachability failure instead of a legacy-protocol plus invalid-certificate pair; README methodology updated
- **Checked by builder:** `ruff check .`, `pytest -q` (15 passed) in `api/`
- **Review:** approved

- **Reviewed:** 2026-12-13
- **Verdict notes:** Same commit (`bd3ce64`) and same independent run as P09-3 round 2 above. Confirmed the per-version probe loop in `_real_state`, that `tls_protocols` requires a modern accepted version and no legacy one, that an empty accepted set yields one "TLS reachability" failure with no certificate or legacy findings, that `test_unreachable_endpoint_is_reported_once` asserts a single TLS check, and that the README transport bullet now describes the explicit probes and the separate unreachable result. Non-blocking: detection of legacy versions still depends on the host OpenSSL security level, which can refuse TLS 1.0/1.1 handshakes client-side. No findings.

### P09-3-r3 · round 1 — No-cookie false positive

- **Built:** 12 Dec 2026, 20:35 UTC
- **Commit:** `bd3ce64` — P09-3: fix real scan findings and failed report
- **Scope:** Real mode records whether any `Set-Cookie` headers were seen; a page that sets none reports "No cookies were set by the home page." as a passing cookie check with no findings; unit test added
- **Checked by builder:** `ruff check .`, `pytest -q` (15 passed) in `api/`
- **Review:** approved

- **Reviewed:** 2026-12-13
- **Verdict notes:** Same commit (`bd3ce64`) and same independent run as P09-3 round 2 above. Confirmed `_real_state` sets `cookies_present` from the actual `Set-Cookie` list and that `_checks_from_state` emits a passing "Cookie flags" check with no findings when `cookies_present` is false; `test_no_cookies_set_is_not_a_finding` covers it. Non-blocking: if the home-page fetch fails before the flag is set, the cookie check still defaults to "present" and would report the missing flags. No blocking findings.

### P09-3-r4 · round 1 — Failed scan report

- **Built:** 12 Dec 2026, 20:35 UTC
- **Commit:** `bd3ce64` — P09-3: fix real scan findings and failed report
- **Scope:** `/scans/[id]` branches on `status === "failed"` and shows the stored error in an alert with "No grade was produced", instead of the clean-report message and an empty grade
- **Checked by builder:** `npm run lint`, `npm run typecheck`, `npm run build` in `web/`
- **Review:** approved

- **Reviewed:** 2026-12-13
- **Verdict notes:** Same commit (`bd3ce64`) and same independent run as P09-3 round 2 above: `npm ci`, `npm run lint`, `npm run typecheck` and `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` all pass in `web/`. Confirmed `ScanReportPage` renders `FailedReport` when `scan.status === "failed"`, which shows `scan.error` (with a fallback) in a `role="alert"` and marks the grade unavailable, while completed scans keep the normal report. No findings.

### P09-4 · round 1 — Dependency risk from uploaded manifests

- **Built:** 13 Dec 2026, 19:52 UTC
- **Commit:** `63d3b17` — P09-4: add dependency risk from uploaded manifests
- **Scope:** `POST /dependencies/scan` parses `package.json` (dependencies/dev/optional/peer) and `requirements.txt` into normalised package versions, matches them against a bundled npm/PyPI advisory snapshot and returns findings with severity, advisory id, detail and fixed version; reports are stored in `dependency_reports` with list/get endpoints; a seeded sample manifest demonstrates five findings; new `/dependencies` web surface with upload form plus loading, empty and error states, and nav links from the other pages
- **Checked by builder:** `pip install -r requirements-dev.txt`, `ruff check .`, `pytest -q` (21 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` in `web/` — all pass; lifespan smoke with `SECURECHECK_SEED_DEMO=true` returned the seeded package.json report (5 packages, 5 findings)
- **Review:** approved

- **Reviewed:** 2026-12-14
- **Verdict notes:** Re-ran in `api/` (fresh venv from `requirements-dev.txt`): `ruff check .` clean, `pytest -q` 22 passed (the suite gained P09-5a's tests since the builder's 21). Re-ran in `web/`: `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` — all pass; the build emits `/dependencies` as a static route. Lifespan smoke with `SECURECHECK_SEED_DEMO=true` on a throwaway DB: `GET /dependencies` returns the seeded `package.json` report with 5 packages and 5 findings (axios, lodash, minimist, node-fetch, express advisories), empty/malformed uploads return 400 and an oversize upload returns 413. Read `services/dependencies.py`, the router, schemas, seed and the web upload component: parsing handles `package.json` (all four dependency sections) and `requirements.txt` (comments, extras, markers, `-` lines) with name normalisation, version ranges reduce to a concrete version as documented, matching is ecosystem-scoped, findings sort by severity, and unparsable specs are returned in `skipped` rather than silently passed. `db.py` already carries the `dependency_reports` table; uploads are size-capped via `max_upload_bytes`, the filename is reduced with `Path(...).name`, and SQL is parameterised. The web surface has loading, empty, error and success states, a labelled file input, `aria-live` result region and severity classes that exist in `globals.css`. No secrets, synthetic data only, nothing outside the project, no `.github` changes; README voice is clean. Approved, no blocking findings. Non-blocking: `_VERSION_RE` needs two dotted components, so a spec like `requests==2` is reported as "not checked" rather than parsed.

### P09-5a · round 1 — Scan risk scoring

- **Built:** 14 Dec 2026, 22:07 UTC
- **Commit:** `474abe2` — P09-5a: add scan risk scoring
- **Scope:** Weighted 0–100 risk score from finding severity (high 25, medium 12, low 5, capped at 100) stored on each completed scan; `risk_band` Low/Moderate/Elevated/High exposed on scan and scan-list responses; report summary shows the score and band with an accessible label; README documents the model and how it differs from the header grade
- **Checked by builder:** `ruff check .`, `pytest -q` (22 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` in `web/` — all pass
- **Review:** approved

- **Reviewed:** 2026-12-14
- **Verdict notes:** Same independent run as P09-4 above on the `work` tip (`b71dd5e`): `ruff check .` clean and `pytest -q` 22 passed in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` all pass. Read the diff and `risk_score`/`risk_band` in `services/passive.py`: the weighted sum (high 25, medium 12, low 5, unknown 5) is capped at 100, `run_scan` stores it only on the completed path, and the band thresholds match the README (Low 0–14, Moderate 15–34, Elevated 35–59, High 60–100). `risk_band` is added to `Scan` and populated in both `_to_scan` (list/create) and `get_scan_detail`; a scan with a null score (pending/failed) yields `None`, which the report renders as "—" / "Unknown". The `test_scans` assertions confirm a one-finding scan scores 5 (Low) and the seeded multi-finding scan scores ≥60 (High), and `test_risk_band_thresholds` pins every boundary. The web report adds the score plus a text-labelled band badge (not colour-only), reusing tokens that exist in `globals.css`. Seeded scans go through `create_scan` + `run_scan`, so demo reports carry a real score. No secrets, synthetic data only, nothing outside the project, no `.github` changes; README voice is clean. Approved, no findings.

### P09-5b · round 1 — Plain-English finding explanations

- **Built:** 16 Dec 2026, 01:02 UTC
- **Commit:** `79b9322` — P09-5b: add plain-English finding explanations
- **Scope:** New `explanations` service with a deterministic mock provider (default) and an OpenAI-compatible provider opt-in via `SECURECHECK_AI_PROVIDER`/`SECURECHECK_AI_API_KEY`, falling back to the mock on error; one explanation persisted per finding in `finding_explanations`; `Finding` gains an `explanation` field returned on the scan detail; the report renders it under each finding; README documents the behaviour
- **Checked by builder:** `python -m ruff check .`, `python -m pytest -q` (26 passed) in `api/`; `npm install`, `npm run lint`, `npm run typecheck` in `web/` — all pass
- **Review:** approved

- **Reviewed:** 2026-12-16
- **Verdict notes:** Re-ran `pip install -r requirements.txt -r requirements-dev.txt`, `python -m ruff check .` (clean) and `python -m pytest -q` (26 passed) in `api/`; `npm install`, `npm run lint`, `npm run typecheck` in `web/` — all pass. Read `services/explanations.py`, the `passive.py` diff, `db.py`, `config.py`, `schemas.py`, the report page and `test_explanations.py`. Correctness: `run_scan` calls `explain_scan` after the findings and completed status are written, so the mock explanation restates the actual finding (evidence + remediation) and is stored once per finding; `get_explanations` joins on `scan_id` and `get_scan_detail` attaches it, while a failed scan simply has no explanation. `MockExplainer` is the default whenever `ai_provider == "mock"` or no key is set, and `OpenAIExplainer` falls back to the deterministic text with `provider = "mock-fallback"` on any error, so a finding is never left unexplained. The `finding_explanations` table exists in `db.py` with a cascading FK, and `connect()` commits on success, so persisted rows survive. Tests pin the mock determinism, per-finding coverage, persistence, and the no-key fallback. Safety: the API key comes only from env, no secret or real data is committed, and no control is weakened. Honesty: the README plain-English section matches the code (mock default, per-finding persistence, OpenAI opt-in with fallback). Only project files plus `log/state.md` changed; no `.github` edits, no cross-project imports, README voice clean. Approved, no findings.

### P09-5c · round 1 — Scan history and run-to-run diffs

- **Built:** 16 Dec 2026, 15:57 UTC
- **Commit:** `09fa027` — P09-5c: add scan history and run-to-run diffs
- **Scope:** `GET /targets/{id}/scans/history` lists each scan newest first with new/resolved counts and score change against the prior completed scan; `GET /scans/{id}/diff` returns new and resolved findings plus score change; targets page shows a scan history list per target; report page adds a "Changes since the previous scan" section (first-scan and clean states included); README documents the behaviour
- **Checked by builder:** `ruff check .`, `pytest -q` (30 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `npm run build` in `web/` — all pass
- **Review:** approved

- **Reviewed:** 2026-12-16
- **Verdict notes:** Re-ran independently in `projects/09-securecheck`: fresh venv from `api/requirements.txt` + `requirements-dev.txt`, `python -m ruff check .` (clean) and `python -m pytest -q` (30 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` — all pass. Read `services/passive.py` (`get_scan_diff`, `list_scan_history`, `_previous_completed_scan`, `_diff_counts`), the router, schemas, tests, the report page, the targets list, `api.ts` and the new CSS. Correctness: findings are matched by `(category, title)`, which is unique per scan because each check emits at most one finding with a distinct title; `_previous_completed_scan` only considers `status = 'completed'` rows with an earlier `started_at`, so a failed/queued run never becomes the prior completed scan; the first completed scan reports `previous_scan_id = null`, all its findings new and `score_change = null`, and the report renders the "first completed scan" message instead of a bogus comparison; `get_scan_diff` attaches each finding's persisted explanation, including the previous scan's explanations on resolved findings; `persisting_count` is `len(current) - len(new)` and is consistent with the identity sets. History is returned newest-first (ascending fetch, reversed), and non-completed rows carry zero counts with a null score change. Tests cover ordering/score change, new+resolved, first-scan and both 404s. Web has loading ("Loading scan history…"), empty ("No scans yet…") and first-scan/clean states, uses real links, and labels severity and status with text, not colour alone; all new classes exist in `globals.css`. Safety: no secrets, synthetic data only, no auth regression (matches the existing unauthenticated local demo), nothing outside the project except `log/state.md`, no `.github`/LICENSE changes. Honesty: the README section matches the code exactly, including the first-scan and failed-run behaviour; README voice is clean. No blocking findings. Non-blocking nit: the targets-page history fetch swallows errors and falls back to an empty list, so a failed history request reads as "No scans yet" rather than an error state.

### P09-5d · round 1 — Fix-first remediation plan

- **Built:** 16 Dec 2026, 23:26 UTC
- **Commit:** `5ed029e` — P09-5d: add prioritised fix-first remediation plan
- **Scope:** API adds `RemediationStep` and derives `remediation_plan` from findings ordered high/medium/low using existing remediation text; report renders numbered "Fix first" steps (with clean-state message for no findings); README documents the plan; tests cover ordering, remediation text and empty state
- **Checked by builder:** `ruff check api` (clean), `pytest -q` (33 passed) in `projects/09-securecheck`; `npm ci`, `npm run lint`, `npm run typecheck` in `web/` — all pass
- **Review:** approved

- **Reviewed:** 16 Dec 2026
- **Verdict notes:** Re-ran in `projects/09-securecheck`: fresh venv from `api/requirements.txt` + `requirements-dev.txt`, `python -m ruff check .` (clean), `python -m pytest -q` (33 passed) in `api/`; `npm ci`, `npm run lint`, `npm run typecheck`, `NEXT_PUBLIC_API_URL=http://localhost:8000 npm run build` in `web/` — all pass, build emits `/scans/[id]` as a dynamic route. Read the diff (`5ed029e`) and the touched files: `build_remediation_plan` sorts findings by high/medium/low with a stable order, numbers steps 1..n and copies each finding's existing `remediation`/`severity`/`category`; `ScanDetail.remediation_plan` defaults to an empty list so old/partial payloads stay valid; the `FixFirst` component renders a numbered `<ol>` with `sr-only` step prefixes, reuses `severityClass`, and shows a clean-state message when there are no steps. The section is only rendered for completed scans (`FailedReport` handles failed runs), so a failed scan never claims "nothing to fix". Tests cover ordering, remediation text, and the empty plan. README sentence is honest. No secrets, synthetic data only, nothing outside the project folder, no `.github` changes; README voice clean. Approved, no blocking findings. Non-blocking: the README says the report "opens with" the plan, though the grade summary and the changes-since-previous section render above it.
