#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Render a recommendation list (JSON sidecar) into a self-contained HTML page.

Usage:
    uv run --script render_shortlist.py <list.json> [out.html]

Default output: the JSON path with .html. Schema: references/shortlist-json.md.
Stdlib only; the page needs no network except optional cover images (Open Library).
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path
from urllib.parse import quote_plus

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "shortlist.html"

# Marketplace link patterns. {isbn} is ISBN-13 (falls back to ISBN-10/ASIN), {q} is "title author".
MARKETS: dict[str, tuple[str, str, str]] = {
    # key: (label, url with isbn, url with query)
    "amazon.com": ("Amazon.com", "https://www.amazon.com/s?k={isbn}&i=stripbooks", "https://www.amazon.com/s?k={q}&i=stripbooks"),
    "amazon.co.uk": ("Amazon UK", "https://www.amazon.co.uk/s?k={isbn}&i=stripbooks", "https://www.amazon.co.uk/s?k={q}&i=stripbooks"),
    "amazon.de": ("Amazon DE", "https://www.amazon.de/s?k={isbn}&i=stripbooks", "https://www.amazon.de/s?k={q}&i=stripbooks"),
    "blackwells": ("Blackwell's", "https://blackwells.co.uk/bookshop/search?keyword={isbn}", "https://blackwells.co.uk/bookshop/search?keyword={q}"),
    "waterstones": ("Waterstones", "https://www.waterstones.com/books/search/term/{isbn}", "https://www.waterstones.com/books/search/term/{q}"),
    "bookshop.org": ("Bookshop.org", "https://bookshop.org/search?keywords={isbn}", "https://bookshop.org/search?keywords={q}"),
    "abebooks": ("AbeBooks", "https://www.abebooks.com/servlet/SearchResults?isbn={isbn}", "https://www.abebooks.com/servlet/SearchResults?kn={q}"),
    "bookfinder": ("BookFinder", "https://www.bookfinder.com/search/?isbn={isbn}", "https://www.bookfinder.com/search/?keywords={q}"),
    "steimatzky": ("Steimatzky", "https://www.steimatzky.co.il/catalogsearch/result/?q={isbn}", "https://www.steimatzky.co.il/catalogsearch/result/?q={q}"),
}
INFO = {
    "goodreads": ("Goodreads", "https://www.goodreads.com/search?q={isbn}", "https://www.goodreads.com/search?q={q}"),
    "openlibrary": ("Open Library", "https://openlibrary.org/isbn/{isbn}", "https://openlibrary.org/search?q={q}"),
}
DEFAULT_MARKETS = ["amazon.com", "amazon.co.uk", "blackwells", "abebooks"]


def esc(v) -> str:
    return html.escape(str(v)) if v not in (None, "") else ""


def money(p: dict | None) -> str:
    if not p or p.get("amount") in (None, ""):
        return ""
    cur = p.get("currency", "USD")
    sym = {"USD": "$", "GBP": "£", "EUR": "€", "ILS": "₪"}.get(cur, cur + " ")
    return f"{sym}{float(p['amount']):.2f}"


def link(url: str, label: str, cls: str = "") -> str:
    return f'<a class="{cls}" href="{esc(url)}" target="_blank" rel="noopener">{esc(label)}</a>'


def build_url(pattern: tuple[str, str, str], ident: str | None, q: str) -> str:
    _, by_isbn, by_q = pattern
    return by_isbn.format(isbn=quote_plus(ident)) if ident else by_q.format(q=quote_plus(q))


def render_pick(p: dict, markets: list[str]) -> str:
    ident = p.get("isbn13") or p.get("isbn10") or p.get("asin")
    q = f"{p.get('title', '')} {p.get('author', '')}".strip()
    cover = ""
    if p.get("isbn13") or p.get("isbn10"):
        cover = (f'<img class="cover" loading="lazy" alt="" '
                 f'src="https://covers.openlibrary.org/b/isbn/{esc(p.get("isbn13") or p.get("isbn10"))}-M.jpg?default=false" '
                 f'onerror="this.remove()">')
    rrp = p.get("rrp") or {}
    rrp_html = ""
    if rrp:
        rrp_html = (f'<div class="rrp"><span class="k">RRP</span> <b>{esc(money(rrp)) or "unknown"}</b>'
                    f'{" · " + esc(rrp.get("format")) if rrp.get("format") else ""}'
                    f'<span class="src">{" — " + esc(rrp.get("source")) if rrp.get("source") else ""}</span></div>')
    rows = []
    for o in p.get("prices", []):
        site = esc(o.get("site"))
        if o.get("url"):
            site = link(o["url"], o.get("site", "link"))
        rows.append(
            f"<tr><td>{site}</td><td>{esc(o.get('format'))}</td><td class='num'>{esc(money(o))}</td>"
            f"<td>{esc(o.get('delivery'))}{' ✓' if o.get('in_time') is True else ' ✗ late' if o.get('in_time') is False else ''}</td><td class='muted'>{esc(o.get('seen'))}</td></tr>")
    prices = (f'<table class="prices"><tr><th>Where</th><th>Format</th><th>Price</th><th>Delivery</th><th>Seen</th></tr>'
              f'{"".join(rows)}</table>') if rows else ""
    mk = [link(build_url(MARKETS[m], ident, q), MARKETS[m][0], "chip") for m in markets if m in MARKETS]
    info = [link(build_url(v, ident, q), v[0], "chip info") for v in INFO.values()]
    for label, url in (p.get("links") or {}).items():
        info.append(link(url, label, "chip info"))
    badge = '<span class="badge">Start here</span>' if p.get("start_here") else ""
    if p.get("flag"):
        badge += f' <span class="badge flag">{esc(p["flag"])}</span>'
    rank = f'<span class="rank">{esc(p.get("rank"))}</span>' if p.get("rank") else ""
    meta = " · ".join(x for x in [esc(p.get("author")), esc(p.get("year")), esc(p.get("edition")),
                                  esc(p.get("isbn13"))] if x)
    verified = f'<div class="muted small">Verified: {esc(p.get("verified"))}</div>' if p.get("verified") else ""
    return f"""
<article class="pick{' start' if p.get('start_here') else ''}">
  {cover}
  <div class="body">
    <h3>{rank}{esc(p.get('title'))} {badge}</h3>
    <div class="meta">{meta}</div>
    <p class="what">{esc(p.get('what'))}</p>
    <p class="why">{esc(p.get('why'))}</p>
    {rrp_html}
    {prices}
    <div class="chips">{''.join(mk)}</div>
    <div class="chips">{''.join(info)}</div>
    {verified}
  </div>
</article>"""


TEMPLATES = TEMPLATE.parent


def css() -> str:
    return (TEMPLATES / "style.css").read_text()


def render_list_body(data: dict, markets: list[str] | None = None, heading_level: str = "h2") -> str:
    """Sections and picks of one list, without page chrome."""
    markets = markets or data.get("marketplaces") or DEFAULT_MARKETS
    sections = data.get("sections") or [{"picks": data.get("picks", [])}]
    body = []
    for s in sections:
        if s.get("heading"):
            body.append(f"<{heading_level}>{esc(s['heading'])}</{heading_level}>")
        if s.get("note"):
            body.append(f'<p class="note">{esc(s["note"])}</p>')
        body.extend(render_pick(p, markets) for p in s.get("picks", []))
    return "\n".join(body)


def notes_html(notes: list[str]) -> str:
    items = "".join(f"<li>{esc(n)}</li>" for n in notes or [])
    return f"<ul>{items}</ul>" if items else ""


def page(title: str, subtitle: str, brief: str, body: str, nav: str = "", notes: str = "",
         crumbs: str = "") -> str:
    return (TEMPLATE.read_text()
            .replace("{{CSS}}", css())
            .replace("{{CRUMBS}}", crumbs)
            .replace("{{TITLE}}", esc(title))
            .replace("{{SUBTITLE}}", esc(subtitle))
            .replace("{{BRIEF}}", esc(brief))
            .replace("{{NAV}}", nav)
            .replace("{{BODY}}", body)
            .replace("{{NOTES}}", notes))


def scope_line(scope: dict | None) -> str:
    """One-line summary of a scope (references/scope.md)."""
    if not scope:
        return ""
    parts = []
    b = scope.get("budget")
    if b and b.get("max") is not None:
        parts.append(f"Budget ≤ {money({'amount': b['max'], 'currency': b.get('currency', 'USD')})}"
                     f" {'per book' if b.get('per', 'book') == 'book' else 'total'}")
    elif "budget" in scope:
        parts.append("No budget limit")
    if scope.get("formats"):
        parts.append(" > ".join(scope["formats"]))
    r = scope.get("recency")
    if r and r.get("since") and r.get("strength", "strong") != "none":
        parts.append(f"{'published' if r.get('strength', 'strong') == 'strong' else 'prefer'} {r['since']}+")
    parts.append(f"needed by {scope['need_by']}" if scope.get("need_by") else "no deadline")
    d = scope.get("deliver_to")
    if isinstance(d, dict) and d.get("address"):
        parts.append(f"delivered to {d['address']}" + (f" → {d['final']}" if d.get("final") else ""))
    elif isinstance(d, str) and d:
        parts.append(f"delivered to {d}")
    return " · ".join(parts)


def subtitle(data: dict) -> str:
    return " · ".join(str(x) for x in [data.get("for"), data.get("date"), scope_line(data.get("scope"))] if x)


def render_list_page(data: dict, crumbs: str = "") -> str:
    return page(data.get("title", "Book shortlist"), subtitle(data), data.get("brief", ""),
                render_list_body(data), notes=notes_html(data.get("notes", [])), crumbs=crumbs)


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".html")
    out.write_text(render_list_page(json.loads(src.read_text())))
    print(out)


if __name__ == "__main__":
    main()
