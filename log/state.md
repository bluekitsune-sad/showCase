# Session state

The checkpoint. Whoever ran last wrote it, and whoever runs next reads it **before doing anything else**. Rewrite this file, never append.

```
status: reviewing
role: reviewer
run: 48642254703
item: P09-1, P09-2
branch: opencode/review-48642254703-p09-1
phase: landing
updated: 10 Dec 2026, 21:05 UTC
next: land verdicts on work, then reset to idle
notes: P09-1 and P09-2 approved; checks re-run on work tip ec43d3d
```
