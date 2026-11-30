---
name: recommend
description: Recommend books from a loose brief ("offbeat and funny", "gift for an architect") using the reader's taste profile; saves the list.
---

# Recommend books

The main skill. Turns a brief into a short, reasoned, verified list.

## Inputs

- The brief: mood, genre, subject, occasion, constraints (price, print only, Prime delivery,
  weight for luggage).
- Who it is for: the reader (default) or another person (a gift).

## Steps

1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`). Read `profile.md`
   and the titles in `inventory/books.json` and `wishlist.json`. For a gift, read
   `people/<slug>.md` if it exists and `inventory/gifts.json` (don't repeat a past gift).
2. Draft 10–15 candidates internally, wide and varied: the obvious pick, the cult pick, one
   outside the stated genre that hits the same *tone*. Drop anything already read, abandoned,
   on the wishlist (unless the brief asks for it) or contrary to "Avoids".
3. Verify each surviving candidate exists (title, author, year) with a web search or the
   marketplace. If price, format or delivery was in the brief, check them via skill
   `find-copy`'s lookup method for the shortlist only. Mark each fact `confirmed` or `assumed`.
4. Deliver 4–7 picks, ranked, each with: title, author, year, one line on what it is, one line
   on why *this reader* would like it (cite a book they loved or a stated preference), and
   price/format/delivery if checked. Group by sub-theme when the brief spans two. End with one
   clear "start here" recommendation.
5. Save the list as `recommendations/YYYY-MM-DD_<slug>.md` (brief, who for, picks, what was
   verified). Append to `log.md`, commit and push.
6. When the user picks one: add it to `wishlist.json` (or `gifts.json` for someone else) with
   `source_list` pointing at the saved file, and offer to open its product page.

## Data storage

Writes `recommendations/*.md`, `inventory/wishlist.json` or `inventory/gifts.json`, `people/*.md`
(new facts about a recipient) and `log.md` in the workspace.

## Notes

- New taste facts the user states while choosing ("I want printed, not US-centric") go into
  `profile.md` under "Stated preferences", dated.
- Never add to cart or buy.
