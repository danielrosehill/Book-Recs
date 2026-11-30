---
name: log-book
description: Record a book the reader finished, abandoned or has thoughts on - verdict, stars, a line on why, tags - in the book-recs workspace.
---

# Log a book

Quick capture after reading, so recommendations learn from fresh verdicts.

## Inputs

Title (and author if ambiguous), plus whatever the user says about it. A verdict word, stars, or
a sentence of opinion are all enough.

## Steps

1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`).
2. Identify the exact book (title, author, year; ISBN if easy). If two editions or two books
   share the title, ask which.
3. Map what the user said to `verdict` and `stars`. Keep their words, condensed, in `note`.
   Derive 2–5 `tags` about *why* (tone, form, subject: `deadpan`, `over-the-top`, `visual`,
   `too-earnest`, `architecture`). Ask nothing more unless the verdict is unclear.
4. Upsert into `inventory/books.json` (update the existing item if it is there). If it was on
   `wishlist.json`, set that item to `received`. If it was a recommendation, note which list.
5. Append to `log.md`, commit and push. If the verdict contradicts `profile.md` (they hated
   something squarely in a "loves" cluster), say so in one line and offer `taste-profile`.

## Data storage

Writes `inventory/books.json`, possibly `inventory/wishlist.json`, and `log.md` in the workspace.
