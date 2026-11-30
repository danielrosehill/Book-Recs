# Scoping a search

Every recommendation search (`recommend`, `batch-recommend`) and every `find-copy` runs inside a
**scope**: five constraints settled before research starts, because they change which
books qualify, which edition to quote and which marketplace to check.

| Field | Meaning | Example values |
|---|---|---|
| `budget` | Price ceiling per book (or for the whole batch), with currency | `{"max": 30, "currency": "USD", "per": "book"}`, `null` = no limit |
| `formats` | Format preference, in order | `["paperback", "hardcover"]`, `["ebook"]`, `["hardcover"]` |
| `need_by` | Date the book must arrive by, absolute | `"2026-12-20"`, `null` = no deadline |
| `recency` | How new the book must be: preferred earliest publication year and how hard to hold it | `{"since": 2022, "strength": "strong"}`; `strength`: `strong` (older only when nothing recent covers it, flagged), `prefer` (tie-breaker), `none` |
| `deliver_to` | Where it is delivered: the address the marketplace quotes for, plus the final destination if it travels on | `{"address": "Storrs, CT (Amazon.com account default)", "final": "Jerusalem, in luggage"}` |

## Step 0: settle the scope

1. Take whatever the user's brief already states.
2. Fill the gaps from the **standing preferences** (`config.yaml` `scope_defaults`, any of the
   five keys; set with skill `preferences`) and the profile's stated preferences. A value in the
   brief overrides a standing one for that search only.
3. Anything still unknown that would change the picks: ask **once**, all gaps in one question,
   each with the default pre-filled ("Budget: no limit? Format: paperback, then hardcover?
   Needed by: no deadline? Delivered to: Storrs, CT?"). If the user says "just go", use the
   defaults and say so in one line.
4. Record the scope in the list JSON (`"scope": {...}`) and the Markdown header. For a batch,
   one scope applies to every list unless a brief overrides it.

## How the scope is applied

- **Budget:** drop candidates whose cheapest copy in an allowed format is over the ceiling;
  if the best book is over, keep it only as a flagged "over budget" pick with its price. With
  a batch budget, report the batch total.
- **Formats:** quote RRP and price for the first allowed format that exists; mention the
  others only when much cheaper. `ebook` changes the marketplace check (Kindle, Kobo, publisher
  DRM-free) and makes weight and delivery irrelevant. A book that exists only in a
  disallowed format is dropped, or flagged when it is the clear best.
- **Need-by:** check the delivery date for `deliver_to.address`; mark each pick `arrives in
  time`, `too late` (keep only if flagged) or `unknown`. If the book must travel on (luggage,
  forwarding), say the marketplace date is to the first address only.
- **Recency:** with `strong`, research recent books first (search by year, publisher
  catalogues, "2025"/"2026" queries), state every pick's publication year and edition, prefer
  the latest edition, and keep an older book only when no recent one covers the ground, flagged
  `older (YYYY)` with one line on why it is still there. Some briefs are about notoriety or
  classics that need time; then say how the preference was applied rather than silently
  ignoring it. `prefer`: newer wins ties. Always check for a newer edition before quoting.
- **Deliver-to:** a delivery date is valid only for the address the page rendered it for
  (read the marketplace's "Deliver to" line). Never transpose a date from one address to
  another. For a destination the marketplace does not ship to, look for a seller that does
  (for Israel: Amazon.com international shipping, Blackwell's, Book Depository successors,
  local shops) or say none was found.
