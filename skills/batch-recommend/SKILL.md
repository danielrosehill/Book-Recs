---
name: batch-recommend
description: Run several book briefs at once ("three searches: X, Y and Z") - one shortlist per brief, researched in parallel, gathered on one batch page in the local recommendations explorer.
---

# Batch recommendations

Several briefs in one request become one **batch**: a shortlist per brief plus a batch page that
shows them all with a jump bar, linked from the explorer index.

## Inputs

The briefs (split the user's message into one brief each), the size per brief (default 3),
who they are for, and the **scope** (budget, formats, recency, need-by, deliver-to:
`${CLAUDE_PLUGIN_ROOT}/references/scope.md`). One scope covers the batch unless a brief
overrides it; a budget may be per book or for the whole batch.

## Steps

0. Settle the scope once for the whole batch (`references/scope.md`, "Step 0"): one
   question covering every gap, defaults pre-filled.
1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`); read `profile.md` and
   the titles in `books.json` and `wishlist.json` once, for all briefs.
2. Research the briefs in parallel: one subagent per brief (a fast model is enough), each told
   the brief, the scope and the reader's constraints (non-US-centric, exclusions) and to return
   candidates with title, author, year, ISBN-13, RRP with source, reputation evidence and
   rejected candidates. Check what each returns; fill gaps yourself when a brief comes back thin.
3. Prices: one pass over all picks with `find-copy`'s lookup method (a single batched fetch from
   one marketplace tab), RRP, street price in the scoped format and delivery date to the scoped address
   per pick; apply the scope (drop or flag over budget, wrong format, too late). With a batch
   budget, give the total.
4. Write each list as `recommend` step 5 does: `recommendations/YYYY-MM-DD_<slug>.md` and `.json`
   (`${CLAUDE_PLUGIN_ROOT}/references/shortlist-json.md`).
5. Write the batch file `recommendations/batches/YYYY-MM-DD_<slug>.json`:
   `{"title", "date", "for", "brief", "scope", "lists": ["<list stem>", ...], "notes": [...]}`.
6. Rebuild the site and open the batch page (skill `present-list`, step 3–4).
7. One `log.md` line for the batch; commit and push.

## Data storage

Writes `recommendations/*.md|json|html`, `recommendations/batches/*.json|html`,
`recommendations/index.html` and `log.md` in the workspace.

## Notes

A brief the user flags as "just one book" still gets a shortlist; lead with the one to buy.
