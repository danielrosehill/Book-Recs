# The reading workspace

All user state lives in one **reading workspace**: a folder the user owns, ideally a private git
repo. The plugin never stores reading history inside itself.

## Finding it

1. Resolve the data folder:
   `CLAUDE_PLUGIN_DATA="${CLAUDE_PLUGIN_DATA}" PLUGIN_DATA_OVERRIDE="${user_config.data_dir}" bash "${CLAUDE_PLUGIN_ROOT}/scripts/overlay-paths.sh" dir`
2. Read `config.yaml` there. Its `workspace:` key is the workspace path.
3. If `config.yaml` is missing, search from the current directory upward for the marker file
   `.book-recs`. If found, use that folder and offer to save it to `config.yaml`.
4. Still nothing: run skill `setup`.

A marker for a different plugin is not a reading workspace. Say so and don't adopt it.

## Layout

```
<workspace>/
├── .book-recs                  marker (YAML: created, subject, backing, repo)
├── CLAUDE.md                   rules for agents working in this repo
├── README.md
├── profile.md                  compiled taste profile (rebuilt by taste-profile; never the source of truth)
├── log.md                      one dated line per change, newest first
├── inventory/
│   ├── books.json              every book the reader has an opinion on, or owns
│   ├── wishlist.json           books they want (accepted recommendations, to-read shelf)
│   └── gifts.json              books considered or given as gifts to other people
├── people/
│   └── <slug>.md               taste notes for gift recipients (what they like, what they own)
├── recommendations/
│   ├── YYYY-MM-DD_<slug>.md    each recommendation list as delivered
│   ├── YYYY-MM-DD_<slug>.json  the same list, machine-readable (references/shortlist-json.md)
│   ├── YYYY-MM-DD_<slug>.html  rendered page from the JSON (skill present-list)
│   ├── batches/YYYY-MM-DD_<slug>.json|html  several lists from one request (skill batch-recommend)
│   └── index.html              explorer over all lists and batches (generated; never hand-edit)
└── imports/
    ├── raw/                    exports exactly as downloaded (Goodreads CSV, Amazon CSV)
    └── processed/              raw files after import-history has merged them
```

## `inventory/books.json`

```json
{
  "schema": "see references/workspace.md in the book-recs plugin",
  "items": [
    {
      "title": "The Art of Invisibility",
      "author": "Kevin Mitnick",
      "year": 2017,
      "isbn13": "9780316380522",
      "asin": "0316380520",
      "status": "read",
      "verdict": "loved",
      "stars": 5,
      "note": "the reader's own words, condensed",
      "tags": ["privacy", "deadpan", "practical"],
      "format": "paperback",
      "finished": "2026-11",
      "recorded": "2026-11-30",
      "source": "goodreads | amazon-orders | kindle | log-book | conversation"
    }
  ]
}
```

- `status`: `read | reading | abandoned | owned-unread | to-read`. `to-read` normally lives in
  `wishlist.json`; it appears here only when imported from a shelf that also carries a rating.
- `verdict`: `loved | liked | ok | disliked | hated | abandoned`, or `null` when unknown
  (for example a purchase with no rating).
- `stars`: 1–5 or `null`. Never invent a rating from a purchase.
- Identity for de-duplication: `isbn13`, else `asin`, else lower-cased `title` + `author` surname.

## `inventory/wishlist.json`

Items: `title, author, why, source_list (recommendations file or "goodreads to-read"), added,
status (wanted | ordered | received | dropped), asin, price_seen, price_date`.

## `inventory/gifts.json`

Items: `title, author, for (person slug), occasion, status (idea | ordered | given | dropped),
why, asin, price_seen, date`. A gift never enters `books.json` (it is not the reader's taste)
unless the reader reads it too.

## Rules every skill follows

- Verify every recommended title exists (title, author, year) before writing it anywhere.
- Never recommend a book already in `books.json` with status `read`, `reading` or `abandoned`.
- Every skill that changes state updates the JSON it touched, adds one line to `log.md`, and,
  if the workspace is a git repo, commits and pushes.
- Dates are absolute (`YYYY-MM-DD`). Prices carry the date they were seen.
- **Scope first.** Budget, format preference, need-by date and deliver-to address are settled
  before research (`references/scope.md`) and saved with the list.
- **RRP, always.** Every recommended book carries its RRP (the publisher's list price) next to
  any street price, in the list, the JSON sidecar and the reply. See "RRP" below.

## RRP

The recommended retail price is the publisher's list price for a stated format and currency.
Sources, best first: the publisher's own product page; the "List Price" Amazon shows struck
through on the product page (`.a-text-price .a-offscreen`, or the `List Price:` text); a
bookseller page that prints the RRP (Blackwell's and Waterstones show the UK RRP). Record
`{amount, currency, format, source}`, the source naming the site and date. Give the RRP of the
format being recommended (print, per the user's formats). If none is published (print on demand,
out of print), say so (`"amount": null`) rather than quoting a street price as the RRP.
