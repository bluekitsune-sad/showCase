# Session state

The checkpoint. Whoever ran last wrote it, and whoever runs next reads it **before doing anything else**. Rewrite this file, never append.

```
status: building
role: builder
run: 47995163413
item: P07-6
branch: opencode/todo-47995163413-p07-6
phase: committed
updated: 8 Dec 2026, 05:41 UTC
next: handoff — tick P07-6 and append REVIEW entry
notes: pytest 30 passed, ruff clean, docker build + /health smoke ok
```
