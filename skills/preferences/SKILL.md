---
name: preferences
description: Show or set the reader's standing book preferences - default budget, format order (ebook/paperback/hardcover), recency, delivery address, need-by - applied to every search unless a brief overrides them. Use on "from now on…", "I always want…", "my standing preferences", "show my preferences".
---

# Standing preferences

Standing preferences are the default **scope** (`${CLAUDE_PLUGIN_ROOT}/references/scope.md`)
for every `recommend`, `batch-recommend` and `find-copy` run. They save asking the same
question each search; a value stated in a brief always wins for that search.

## Where they live

| What | File | Why |
|---|---|---|
| Machine-readable defaults | `config.yaml` → `scope_defaults` (budget, formats, recency, need_by, deliver_to) | Read by step 0 of every search |
| The user's words, dated | workspace `profile.md` → "Stated preferences" | Taste context; never edited away |

`config.yaml` is in the plugin's data folder (`references/workspace.md`, "Finding it").
`formats` at the top level of `config.yaml` is the older home of the format order; keep it in
step with `scope_defaults.formats`.

## Steps

1. **Show** (no change asked): print `scope_defaults` as a short table, with what is unset
   (= asked per search).
2. **Set:** map what the user said onto the five keys (`references/scope.md` gives the shapes).
   "Up to date, recently released" → `recency: {since: <current year − 4>, strength: strong}`
   unless they give a year. "Preferably paperback" → `formats: [paperback, hardcover]`.
   A constraint said for one search only ("ASR under $50") is not standing: apply it to that
   search and ask whether to make it standing only if they say "always" or similar.
3. Write `config.yaml` (YAML, keep other keys and comments), and add a dated line with the
   user's own phrasing to `profile.md` "Stated preferences".
4. Show the new table. Log one line in the workspace `log.md`, commit and push the workspace.

## Data storage

Writes `config.yaml` (data folder) and `profile.md`, `log.md` in the workspace.
