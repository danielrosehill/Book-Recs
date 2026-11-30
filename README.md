# Book Recs

Book recommendations grounded in your own reading history. Import what you've read from Goodreads,
StoryGraph and Amazon, log verdicts as you finish books, keep a compiled taste profile, and ask
for recommendations from a loose brief or "more like this". It then finds a copy you can actually
get: the right edition and format, the price, whether it's Prime, and the delivery date.

Your reading history never lives in the plugin. It lives in a **reading workspace** you own,
ideally a private git repo, which `setup` creates or connects.

## Skills

| Skill | What it does |
|---|---|
| `setup` | Create or connect the reading workspace; record where it is |
| `import-history` | Merge Goodreads / StoryGraph library CSVs and Amazon order-history CSVs (books only) into the workspace, de-duplicated |
| `log-book` | Record a verdict on a book: stars, a line on why, tags |
| `taste-profile` | Rebuild `profile.md`: loves, avoids, authors, format preferences, with example titles |
| `recommend` | Main skill: a ranked, verified list from a brief ("offbeat gift for an architect"), saved to the workspace with RRP on every pick; "shortlist" gives exactly N |
| `more-like-this` | "If you liked X, you might also like…", each pick linked to the seed book |
| `find-copy` | Edition, format, RRP, price, Prime, delivery date and weight on Amazon (or other bookshops) |
| `batch-recommend` | Several briefs at once: parallel research, a shortlist each, one batch page |
| `preferences` | Standing preferences (budget, format order, recency, delivery, need-by) applied to every search |
| `present-list` | Rebuild the local explorer (index by date with search, list and batch pages with covers, RRP, prices, marketplace links) and open it in Chrome |

Gifts are first-class: recommend for another person, keep their taste notes in `people/`, and
track ideas and gifts given in `inventory/gifts.json`, separate from your own taste.

## Workspace

Layout and JSON schemas: [`references/workspace.md`](references/workspace.md).
Amazon lookup field notes (search filters, selectors, gotchas): [`references/amazon-lookup.md`](references/amazon-lookup.md).

The workspace location is stored in `config.yaml` in the plugin's data folder, resolved by
`scripts/overlay-paths.sh` ([Public Plugin, Private Overlay](https://github.com/danielrosehill/Public-Plugin-Private-Overlay)
standard): `$BOOK_RECS_HOME`, the plugin's `data_dir` setting, `~/.config/plugin-data.env`, else
`~/.claude-user-data/book-recs/`.

## Requirements

- `uv` (runs the stdlib-only importer `scripts/import_history.py`)
- For `find-copy`: a browser the agent can drive (for example Claude in Chrome) with the user
  already signed in to the bookshop. The plugin never signs in, adds to cart or buys.

## Installation

```bash
claude plugins marketplace add danielrosehill/Claude-Code-Plugins
claude plugins install book-recs@danielrosehill
```

## License

MIT
