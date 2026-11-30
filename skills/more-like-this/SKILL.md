---
name: more-like-this
description: "If you liked this, you might also like" - book recommendations seeded from one or more books the reader enjoyed, each linked to the seed.
---

# More like this

Recommendations anchored on specific books rather than a brief.

## Inputs

One or more seed books (title, optionally author), and optionally which quality to chase: "the
tone", "the subject", "the format", "the author's voice".

## Steps

1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`). Find the seeds in
   `inventory/books.json`; their `note` and `tags` say what the reader liked about them. A seed
   not yet logged: ask for a one-line verdict and record it via `log-book` first.
2. Name the 2–3 qualities that make each seed work for this reader (for example "deadpan
   instructions taken to an absurd extreme"). If the user named a quality, use only that.
3. Find candidates along each quality separately: same author, same niche or publisher, same
   tone in a different subject, and the books the seed's own author cites or blurbs. Exclude
   anything already read, abandoned or on the wishlist.
4. Verify existence and, if relevant, format and price, as in `recommend` step 3.
5. Deliver 4–7 picks, each with an explicit link: "Like *<seed>* because …; different in …".
   Save to `recommendations/YYYY-MM-DD_like-<seed-slug>.md`, append to `log.md`, commit and push.

## Data storage

Writes `recommendations/*.md` and `log.md` (and `books.json` via `log-book` for new seeds).
