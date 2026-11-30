---
name: import-history
description: Import past reading into book-recs - Goodreads or StoryGraph library CSV, Amazon order history CSV - merged and de-duplicated.
---

# Import reading history

Builds the ground truth for taste: what the reader has read, rated, abandoned, owns or wants.

## Inputs

Any of these, dropped into `<workspace>/imports/raw/`:

| Source | How the user gets it |
|---|---|
| Goodreads | goodreads.com → My Books → Import and export → Export Library → `goodreads_library_export.csv` |
| Amazon physical orders | amazon.com → Account → Request your data → "Your Orders" → `Retail.OrderHistory.*.csv` (arrives by email, can take days) |
| Kindle library | amazon.com → Manage Your Content and Devices → Books; or the same data request's `Digital.Content.*` files |
| StoryGraph | Manage account → Export StoryGraph library (CSV) |

If nothing is there, tell the user which export to request and stop. Never sign in on their
behalf; a signed-in browser tab they already have open may be read, not logged into.

## Steps

1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`, "Finding it").
2. Run the importer on every raw file:
   `uv run "${CLAUDE_PLUGIN_ROOT}/scripts/import_history.py" --workspace <workspace> <files...>`
   It detects the format from the header row, maps it to the `books.json` / `wishlist.json`
   schema, merges with existing items (de-duplicated by ISBN-13, ASIN, then title + author),
   never overwrites a verdict or note the user wrote by hand, and prints counts as JSON.
   - Goodreads: `read` shelf → `books.json` (stars → verdict: 5 loved, 4 liked, 3 ok, 2 disliked,
     1 hated, 0 = unrated `null`); `currently-reading` → `reading`; `to-read` → `wishlist.json`.
     The `My Review` text becomes `note`.
   - Amazon orders: only rows whose ASIN is an ISBN-10 (books). They become `owned-unread`
     with verdict `null` unless the book is already known.
3. Show the counts and the books that are owned but have no verdict; offer to run `log-book` on a
   handful the user remembers. Move processed files to `imports/processed/`.
4. Append to `log.md`, commit and push. Offer `taste-profile` next.

## Data storage

Reads `imports/raw/`; writes `inventory/books.json`, `inventory/wishlist.json`, `log.md` and
moves files into `imports/processed/`, all inside the workspace.

## Notes

The importer is stdlib-only Python. Formats it does not recognise are reported, not guessed: add a
mapping to the script rather than hand-editing JSON.
