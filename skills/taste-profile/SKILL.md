---
name: taste-profile
description: Rebuild the reader's book taste profile (loves, avoids, favourite authors, formats) from their verdicts, notes and imported history.
---

# Rebuild the taste profile

`profile.md` is a digest the recommenders read first. It is compiled, never hand-maintained, and
never the source of truth: `inventory/books.json` is.

## Steps

1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`).
2. Read `inventory/books.json`, `inventory/wishlist.json` and any "Stated preferences" section
   already in `profile.md` (things the user said outright, not derived from ratings; keep these).
3. Write `profile.md` with these sections, each claim citing 1–3 example titles:
   - **Stated preferences**: kept verbatim from the previous profile, plus anything new the user
     said in this conversation (dated).
   - **Loves**: clusters from `loved`/`liked` items (tone, form, subject), strongest first.
   - **Avoids**: only patterns seen in two or more `disliked`/`hated`/`abandoned` items.
   - **Authors**: favourites, and authors to stop recommending.
   - **Format and practicalities**: print vs ebook, length, country or market constraints.
   - **Open questions**: gaps that would most improve recommendations (one line each).
   - Footer: item counts and the date compiled.
4. Append to `log.md`, commit and push.

## Data storage

Rewrites `profile.md` and appends to `log.md` in the workspace.
