# Session state

The checkpoint. Whoever ran last wrote it, and whoever runs next reads it **before doing anything else**. Rewrite this file, never append.

```
status: reviewing
role: reviewer
run: 48882280374
item: P09-3
branch: opencode/review-48882280374-p09-3
phase: verdict
updated: 11 Dec 2026, 22:00 UTC
next: write changes-requested verdict for P09-3, then land on work
notes: checks pass; real-mode correctness/safety defects found (SSRF guard, TLS protocol, cookie false positives, failed-scan state)
```
