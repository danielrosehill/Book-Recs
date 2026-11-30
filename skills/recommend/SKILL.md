---
name: recommend
description: Recommend books from a loose brief ("offbeat and funny", "gift for an architect") using the reader's taste profile; saves the list.
---

# Recommend books

The main skill. Turns a brief into a short, reasoned, verified list.

## Inputs

- The brief: mood, genre, subject, occasion.
- The **scope**: budget, format preference (ebook / paperback / hardcover), recency, need-by
  date and where it is delivered. See `${CLAUDE_PLUGIN_ROOT}/references/scope.md`.
- Who it is for: the reader (default) or another person (a gift).
- Size: a full list (default, 4–7 picks) or a **shortlist** when the user asks for one or names a
  number ("three for each"): exactly that many picks, default 3.
- Several briefs in one message: use skill `batch-recommend` instead.

## Steps

0. Settle the scope (`references/scope.md`, "Step 0"): take it from the brief and
   the standing preferences (`config.yaml` `scope_defaults`, skill `preferences`); ask once, in one question, for any gap that would change
   the picks.
1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`). Read `profile.md`
   and the titles in `inventory/books.json` and `wishlist.json`. For a gift, read
   `people/<slug>.md` if it exists and `inventory/gifts.json` (don't repeat a past gift).
2. Draft 10–15 candidates internally, wide and varied: the obvious pick, the cult pick, one
   outside the stated genre that hits the same *tone*. Drop anything already read, abandoned,
   on the wishlist (unless the brief asks for it) or contrary to "Avoids". With a recency
   scope, search for recent books first rather than filtering a list of classics.
3. Verify each surviving candidate exists (title, author, year) with a web search or the
   marketplace. For every pick find the **RRP** (publisher list price; method in
   `references/workspace.md`, "RRP") and the current street price on the user's first
   marketplace via skill `find-copy`'s lookup method, in the scoped format, with the delivery
   date to the scoped address. Apply the scope (`references/scope.md`, "How the scope is
   applied"): drop or flag picks over budget, in a disallowed format or arriving too late.
   Mark each fact `confirmed` or `assumed`.
4. Deliver 4–7 picks, ranked, each with: title, author, year, one line on what it is, one line
   on why *this reader* would like it (cite a book they loved or a stated preference), the RRP
   (always), the street price and format, and the delivery date with the address it is for
   (`arrives in time` / `too late` when there is a need-by date). Group by sub-theme when the brief spans two. End with one
   clear "start here" recommendation.
5. Save the list as `recommendations/YYYY-MM-DD_<slug>.md` (brief, who for, scope, picks with
   RRP, prices and delivery, what was verified) **and** its JSON sidecar `recommendations/YYYY-MM-DD_<slug>.json`
   (`${CLAUDE_PLUGIN_ROOT}/references/shortlist-json.md`). Rebuild the explorer and open the list with skill
   `present-list` (always for a shortlist; for a full list unless the user is not at a desktop).
   Append to `log.md`, commit and push.
6. When the user picks one: add it to `wishlist.json` (or `gifts.json` for someone else) with
   `source_list` pointing at the saved file, and offer to open its product page.

## Data storage

Writes `recommendations/*.md|json|html`, `inventory/wishlist.json` or `inventory/gifts.json`, `people/*.md`
(new facts about a recipient) and `log.md` in the workspace.

## Notes

- New taste facts the user states while choosing ("I want printed, not US-centric") go into
  `profile.md` under "Stated preferences", dated.
- Never add to cart or buy.
