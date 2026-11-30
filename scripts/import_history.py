#!/usr/bin/env python3
"""Merge reading-history exports into a book-recs workspace.

Usage: import_history.py --workspace DIR FILE [FILE ...]

Detects the format from the CSV header: Goodreads library export, StoryGraph export,
Amazon "Your Orders" Retail.OrderHistory CSV. Prints a JSON summary. Stdlib only.
Never overwrites a verdict, stars or note already present (the user's own words win).
"""
import argparse, csv, datetime, json, re, sys
from pathlib import Path

TODAY = datetime.date.today().isoformat()
STARS_TO_VERDICT = {5: "loved", 4: "liked", 3: "ok", 2: "disliked", 1: "hated"}


def clean_isbn(v):
    v = re.sub(r"[^0-9Xx]", "", v or "")
    return v.upper() or None


def isbn10_to_13(i10):
    if not i10 or len(i10) != 10:
        return None
    core = "978" + i10[:9]
    s = sum(int(c) * (1 if n % 2 == 0 else 3) for n, c in enumerate(core))
    return core + str((10 - s % 10) % 10)


def norm_key(item):
    if item.get("isbn13"):
        return "i:" + item["isbn13"]
    if item.get("asin"):
        return "a:" + item["asin"]
    surname = (item.get("author") or "").split()[-1:] or [""]
    return "t:" + re.sub(r"\W+", "", (item.get("title") or "").lower()) + "|" + surname[0].lower()


def stars_verdict(raw):
    try:
        s = int(float(raw or 0))
    except ValueError:
        s = 0
    return (s or None), STARS_TO_VERDICT.get(s)


def year_of(*vals):
    for v in vals:
        m = re.search(r"\d{4}", v or "")
        if m:
            return int(m.group())
    return None


def from_goodreads(row):
    isbn = clean_isbn(row.get("ISBN"))
    isbn13 = clean_isbn(row.get("ISBN13")) or isbn10_to_13(isbn)
    stars, verdict = stars_verdict(row.get("My Rating"))
    shelf = (row.get("Exclusive Shelf") or "").strip()
    status = {"read": "read", "currently-reading": "reading", "to-read": "to-read"}.get(shelf, shelf or "read")
    if status == "read" and "abandon" in (row.get("Bookshelves") or "").lower():
        status, verdict = "abandoned", "abandoned"
    item = {
        "title": (row.get("Title") or "").strip(),
        "author": (row.get("Author") or "").strip(),
        "year": year_of(row.get("Original Publication Year"), row.get("Year Published")),
        "isbn13": isbn13, "asin": isbn,
        "status": status, "verdict": verdict, "stars": stars,
        "note": re.sub(r"<[^>]+>", " ", row.get("My Review") or "").strip() or None,
        "tags": [t.strip() for t in (row.get("Bookshelves") or "").split(",") if t.strip()],
        "format": (row.get("Binding") or "").lower() or None,
        "finished": (row.get("Date Read") or "").replace("/", "-")[:7] or None,
        "recorded": TODAY, "source": "goodreads",
    }
    return item


def from_storygraph(row):
    isbn = clean_isbn(row.get("ISBN/UID"))
    stars, verdict = stars_verdict(row.get("Star Rating"))
    rs = (row.get("Read Status") or "").strip()
    status = {"read": "read", "currently-reading": "reading", "to-read": "to-read", "did-not-finish": "abandoned"}.get(rs, "read")
    if status == "abandoned":
        verdict = "abandoned"
    return {
        "title": (row.get("Title") or "").strip(), "author": (row.get("Authors") or "").strip(),
        "year": None, "isbn13": isbn if isbn and len(isbn) == 13 else isbn10_to_13(isbn),
        "asin": isbn if isbn and len(isbn) == 10 else None,
        "status": status, "verdict": verdict, "stars": stars,
        "note": (row.get("Review") or "").strip() or None,
        "tags": [t.strip() for t in (row.get("Moods") or "").split(",") if t.strip()],
        "format": (row.get("Format") or "").lower() or None,
        "finished": (row.get("Last Date Read") or "").replace("/", "-")[:7] or None,
        "recorded": TODAY, "source": "storygraph",
    }


def from_amazon(row):
    asin = (row.get("ASIN") or "").strip().upper()
    if not re.fullmatch(r"\d{9}[\dX]", asin):  # books only: ASIN is an ISBN-10
        return None
    return {
        "title": (row.get("Product Name") or "").strip(), "author": None, "year": None,
        "isbn13": isbn10_to_13(asin), "asin": asin,
        "status": "owned-unread", "verdict": None, "stars": None, "note": None, "tags": [],
        "format": None, "finished": None,
        "bought": (row.get("Order Date") or "")[:10] or None,
        "recorded": TODAY, "source": "amazon-orders",
    }


def detect(header):
    h = set(header)
    if {"Exclusive Shelf", "My Rating"} <= h:
        return "goodreads", from_goodreads
    if {"Read Status", "Star Rating"} <= h:
        return "storygraph", from_storygraph
    if {"ASIN", "Product Name"} <= h:
        return "amazon-orders", from_amazon
    return None, None


def load(path):
    if path.exists():
        return json.loads(path.read_text())
    return {"schema": "see references/workspace.md in the book-recs plugin", "items": []}


def merge(store, item):
    """Add item or fill gaps in an existing one. User-written fields are never overwritten."""
    idx = {norm_key(i): i for i in store["items"]}
    # also match by title+author when the stored item has no ISBN
    k = norm_key(item)
    existing = idx.get(k)
    if not existing:
        tk = norm_key({"title": item["title"], "author": item.get("author") or ""})
        existing = next((i for i in store["items"] if norm_key({"title": i["title"], "author": i.get("author") or ""}) == tk), None)
    if not existing:
        store["items"].append(item)
        return "added"
    changed = False
    for f, v in item.items():
        if v in (None, [], "") or f in ("recorded", "source"):
            continue
        if existing.get(f) in (None, [], ""):
            existing[f] = v
            changed = True
        elif f == "status" and existing[f] == "owned-unread" and v != "owned-unread":
            existing[f] = v
            changed = True
    return "updated" if changed else "unchanged"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", required=True, type=Path)
    ap.add_argument("files", nargs="+", type=Path)
    a = ap.parse_args()
    inv = a.workspace / "inventory"
    books, wish = load(inv / "books.json"), load(inv / "wishlist.json")
    summary = {"files": [], "unrecognised": []}
    for f in a.files:
        with f.open(newline="", encoding="utf-8-sig") as fh:
            rd = csv.DictReader(fh)
            kind, fn = detect(rd.fieldnames or [])
            if not kind:
                summary["unrecognised"].append(str(f))
                continue
            counts = {"added": 0, "updated": 0, "unchanged": 0, "wishlist": 0, "skipped_non_book": 0}
            for row in rd:
                item = fn(row)
                if item is None:
                    counts["skipped_non_book"] += 1
                    continue
                if not item["title"]:
                    continue
                if item["status"] == "to-read":
                    w = {"title": item["title"], "author": item["author"], "why": None,
                         "source_list": f"{kind} to-read", "added": TODAY, "status": "wanted",
                         "asin": item["asin"], "isbn13": item["isbn13"], "price_seen": None, "price_date": None}
                    if merge(wish, w) == "added":
                        counts["wishlist"] += 1
                    continue
                counts[merge(books, item)] += 1
            summary["files"].append({"file": str(f), "format": kind, **counts})
    inv.mkdir(parents=True, exist_ok=True)
    (inv / "books.json").write_text(json.dumps(books, indent=2, ensure_ascii=False) + "\n")
    (inv / "wishlist.json").write_text(json.dumps(wish, indent=2, ensure_ascii=False) + "\n")
    summary["totals"] = {"books": len(books["items"]), "wishlist": len(wish["items"]),
                         "owned_no_verdict": sum(1 for i in books["items"] if i.get("verdict") is None)}
    json.dump(summary, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
