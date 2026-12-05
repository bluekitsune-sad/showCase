# Session state

The checkpoint. Whoever ran last wrote it, and whoever runs next reads it **before doing anything else**. Rewrite this file, never append.

```
status: building
role: builder
run: 47579647421
item: P07-3
branch: opencode/todo-47579647421-documind
phase: committed
updated: 5 Dec 2026, 23:04 UTC
next: tick P07-3, append the REVIEW entry, then land the branch
notes: npm run lint, typecheck and build pass in web/
```
