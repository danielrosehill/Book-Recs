# Looking books up on Amazon.com

Field notes, confirmed 2026-11-30 in a signed-in Chrome session on amazon.com (Claude in Chrome
`javascript_tool`, run from any amazon.com tab). Use a dedicated Amazon skill instead if one is
installed (for example an `amazon` plugin's search skill); these notes are the fallback.

## Search URL

```
https://www.amazon.com/s?k=<query>&i=stripbooks&rh=p_85%3A2470955011%2Cp_36%3A-2000
```

| Parameter | Meaning |
|---|---|
| `i=stripbooks` | Books department only |
| `rh=p_85:2470955011` | Prime-eligible only |
| `rh=p_36:-2000` | Price ceiling in **cents** (`-2000` = under $20). Combine filters in one `rh` with `,` |
| `rh=p_72:1248915011` | 4 stars and up |

Delivery dates shown are for the account's default address. Read the "Deliver to" line before
quoting a date: a date rendered for one address says nothing about another country.

## Fetching many searches at once

From an amazon.com tab, `fetch('/s?...')` with the session's cookies works and is far cheaper than
navigating. Parse with `DOMParser`:

- result cards: `[data-component-type="s-search-result"]`, ASIN in `data-asin`
  (for books the ASIN is the ISBN-10)
- skip sponsored cards: those containing `.puis-sponsored-label-text`
- title: `h2`; price: `.a-price .a-offscreen`; rating: `[aria-label*="out of 5"]`
- format: the card text contains `Paperback`, `Hardcover`, `Mass Market` or `Kindle`
- delivery date: regex `delivery (\w{3}, \w{3} \d+)` on the card text

Tool output is truncated around 1,000 characters: return compact pipe-separated rows, or stash
results on `window.__x` and page through them.

## Product page facts

`fetch('/dp/<ASIN>')`, parse, then read rows from `tr, #detailBullets_feature_div li` (strip
U+200E/U+200F marks). Books carry `Print length`, `Item Weight` and `Dimensions` there. The list price (RRP), when Amazon
shows one, is the struck-through price: `.a-text-price .a-offscreen` near `#corePrice_feature_div`,
or text `List Price:` on the page; a search card's struck price is `.a-price.a-text-price .a-offscreen`. Amazon
rarely lists **package** dimensions for any product; what is shown is the item itself.

## Gotchas

- A search that returns `$0.00` or no price usually means only used or third-party copies:
  out of print. Say so rather than quoting it.
- Out-of-print classics show collector prices ($50–$200) on the first card. Check other formats
  before calling a book expensive.
- Never add to cart or buy. Open the product page and let the user decide.
