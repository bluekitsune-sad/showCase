# Session state

The checkpoint. Whoever ran last wrote it, and whoever runs next reads it **before doing anything else**. It is the reason a cut-off run can continue instead of starting over.

Rewrite this file. Never append to it. Only clear a state you wrote yourself — a reviewer that finds `status: idle` leaves it alone.

```
status: building
role: builder
run: 46270278129
item: P01-3-r2
branch: opencode/todo-46270278129-p01-3-r2
phase: handoff-committed
updated: 29 Nov 2026, 14:13 UTC
next: land opencode/todo-46270278129-p01-3-r2 on work
notes: P01-3-r2 handed to review; All pieces now includes sold-out matches with size/colour; lint/typecheck/build pass
```

**Fields**

| Field | Meaning |
| --- | --- |
| `status` | `idle` · `building` · `reviewing` |
| `role` | `builder` or `reviewer` — who owns the checkpoint |
| `run` | GitHub run id, so a log entry can be matched to a session |
| `item` | TODO id, or review entry id |
| `branch` | the `opencode/*` branch the work lives on |
| `phase` | `implementing` · `committed` · `handoff-committed` · `landing` · `checking` · `verdict` |
| `updated` | UTC timestamp from `date -u "+%-d %b %Y, %H:%M UTC"` |
| `next` | the single next action, in plain words |
| `notes` | anything half-done, skipped, or waiting |

Only what is committed and pushed survives a killed runner. Commit early, not at the end.
