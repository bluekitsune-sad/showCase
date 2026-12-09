# Session state

The checkpoint. Whoever ran last wrote it, and whoever runs next reads it **before doing anything else**. Rewrite this file, never append.

```
status: building
role: builder
run: 48211994740
item: P09-1
branch: opencode/todo-48211994740-p09-1
phase: handoff-committed
updated: 9 Dec 2026, 02:28 UTC
next: merge task branch to work and land
notes: scaffold commit d45d67c; checks pass (ruff, pytest 2, lint, typecheck, build)
```
