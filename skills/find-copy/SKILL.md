---
name: find-copy
description: Find a book to buy - edition, format (paperback/hardcover), price, Prime eligibility, delivery date, weight - on Amazon or other bookshops.
---

# Find a copy

For a chosen title: the right edition, where to get it and when it would arrive.

## Inputs

Title (and author) and the scope: budget, format preference (ebook / paperback / hardcover),
recency, need-by date, deliver-to address (`${CLAUDE_PLUGIN_ROOT}/references/scope.md`). Gaps come from
`config.yaml` (`scope_defaults`, `marketplaces`, `formats`); ask once for any gap that matters.
Prime matters only when the need-by date is close.

## Steps

1. If a dedicated marketplace skill is installed (for example an `amazon` plugin search skill),
   use it. Otherwise follow `${CLAUDE_PLUGIN_ROOT}/references/amazon-lookup.md` in the user's own
   signed-in browser tab.
2. Search the books department with the Prime filter when Prime was asked for. Ignore sponsored
   results. Collect each format on offer: price, Prime yes/no, delivery date, rating and count.
3. Open the best match's product page facts: print length, weight, dimensions, publisher, year
   and edition. Prefer the newest edition unless the user wants a specific one.
4. Find the RRP (publisher list price) for that format: method in
   `${CLAUDE_PLUGIN_ROOT}/references/workspace.md`, "RRP".
5. Report: the recommended edition first (RRP, price, format, Prime, delivery date and the address
   it was quoted for, weight), then alternatives (other formats, cheaper used copies). Say plainly
   if the book is out of print (no new copies, collector prices).
6. Open the product page in a new tab if the user asks. Update the price, RRP and ASIN on the
   matching `wishlist.json` or `gifts.json` item, append to `log.md`, commit and push.

## Data storage

Updates `inventory/wishlist.json` or `inventory/gifts.json` and `log.md` in the workspace.

## Notes

Reads a signed-in shopping session. Never adds to cart, never checks out, never signs in.
Delivery dates are only valid for the address the page rendered them for.
