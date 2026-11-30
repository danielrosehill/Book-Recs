# Shortlist JSON sidecar

Every saved list `recommendations/YYYY-MM-DD_<slug>.md` gets a machine-readable twin
`recommendations/YYYY-MM-DD_<slug>.json`. `scripts/render_shortlist.py` turns it into
`recommendations/YYYY-MM-DD_<slug>.html` (template `templates/shortlist.html`).

```json
{
  "title": "ASR fundamentals for practitioners",
  "brief": "the user's brief, condensed",
  "for": "Daniel",
  "date": "2026-11-30",
  "scope": {"budget": {"max": 40, "currency": "USD", "per": "book"},
            "formats": ["paperback", "hardcover"], "need_by": "2026-12-20",
            "deliver_to": {"address": "Storrs, CT (Amazon.com default)", "final": "Jerusalem, in luggage"}},
  "marketplaces": ["amazon.com", "amazon.co.uk", "blackwells", "abebooks"],
  "sections": [
    {
      "heading": "optional sub-theme",
      "note": "optional one-liner",
      "picks": [
        {
          "rank": 1,
          "title": "Speech and Language Processing",
          "author": "Dan Jurafsky, James H. Martin",
          "year": 2025,
          "edition": "3rd ed.",
          "isbn13": "9780000000000",
          "asin": "0000000000",
          "what": "one line on what it is",
          "why": "one line on why this reader",
          "start_here": true,
          "rrp": {"amount": 89.99, "currency": "USD", "format": "hardcover",
                  "source": "publisher page, 2026-11-30"},
          "prices": [
            {"site": "Amazon.com", "format": "paperback", "amount": 54.10, "currency": "USD",
             "delivery": "Dec 4 (Storrs, CT)", "in_time": true, "seen": "2026-11-30",
             "url": "https://www.amazon.com/dp/..."}
          ],
          "links": {"Publisher": "https://...", "Free draft": "https://..."},
          "verified": "title/author/year confirmed (publisher); price confirmed (Amazon)"
        }
      ]
    }
  ],
  "notes": ["free-text footnotes shown at the bottom"]
}
```

- `rrp` is the publisher's list price (recommended retail price), **required**: see "RRP" in
  `workspace.md`. If no list price can be found, keep the object with `"amount": null` and say
  where you looked in `source`.
- `scope`: see `scope.md`. Shown under the title of the list and batch pages. A pick outside
  the scope carries `"flag": "over budget" | "too late" | "ebook only" | ...`.
- `marketplaces` keys known to the renderer: `amazon.com`, `amazon.co.uk`, `amazon.de`,
  `blackwells`, `waterstones`, `bookshop.org`, `abebooks`, `bookfinder`, `steimatzky`.
  Default: the user's `config.yaml` `marketplaces` plus `link_marketplaces`, else
  `amazon.com, amazon.co.uk, blackwells, abebooks`.
- Marketplace links are ISBN searches (fall back to title + author), so they never go stale the
  way a product URL can. Put a verified product URL in `prices[].url`.
- Covers come from Open Library by ISBN and are dropped silently when missing.
