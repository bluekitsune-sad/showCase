# Session state

The checkpoint. Whoever ran last wrote it, and whoever runs next reads it **before doing anything else**. Rewrite this file, never append.

```
status: reviewing
role: reviewer
run: 47995163413
item: P07-6
branch: opencode/review-47995163413-p07-6
phase: verdict
updated: 8 Dec 2026, 05:47 UTC
next: land P07-6 approval on work, then idle
notes: re-ran ruff and pytest (30 passed), built and smoked the Docker image; approved
```
