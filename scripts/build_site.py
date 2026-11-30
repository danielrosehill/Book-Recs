#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Build the local recommendations explorer for a reading workspace.

Usage:
    uv run --script build_site.py <workspace>

Renders, inside <workspace>/recommendations/:
  - <list>.html for every <list>.json             (single list page)
  - batches/<batch>.html for every batches/*.json (several lists on one page, with a jump bar)
  - index.html                                    (explorer: every list and batch by date, live search)
Lists that only have a .md still appear in the index, linked to the .md.
All links are relative, so the site works from file:// and from any static host. Stdlib only.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # survives python -I
from render_shortlist import (TEMPLATES, css, esc, money, notes_html, page,  # noqa: E402
                              render_list_body, render_list_page, subtitle)

STEM = re.compile(r"^(\d{4}-\d{2}-\d{2})_(.+)$")


def picks_of(data: dict) -> list[dict]:
    if data.get("sections"):
        return [p for s in data["sections"] for p in s.get("picks", [])]
    return data.get("picks", [])


def md_title(path: Path) -> tuple[str, str]:
    title, brief = path.stem, ""
    for line in path.read_text().splitlines():
        if line.startswith("# ") and title == path.stem:
            title = line[2:].strip()
        elif line.lower().startswith("brief:") and not brief:
            brief = line.split(":", 1)[1].strip()
    return title, brief


def build(ws: Path) -> Path:
    rec = ws / "recommendations"
    bdir = rec / "batches"
    lists: dict[str, dict] = {}

    # 1. single lists
    for j in sorted(rec.glob("*.json")):
        data = json.loads(j.read_text())
        crumbs = '<div class="crumbs"><a href="index.html">← All recommendations</a></div>'
        j.with_suffix(".html").write_text(render_list_page(data, crumbs=crumbs))
        lists[j.stem] = {"stem": j.stem, "href": f"{j.stem}.html", "kind": "list", "data": data}
    for m in sorted(rec.glob("*.md")):
        if m.stem in lists or not STEM.match(m.stem):
            continue
        title, brief = md_title(m)
        lists[m.stem] = {"stem": m.stem, "href": f"{m.stem}.md", "kind": "notes",
                         "data": {"title": title, "brief": brief, "date": STEM.match(m.stem)[1]}}

    # 2. batches
    batches = []
    for b in sorted(bdir.glob("*.json")) if bdir.exists() else []:
        bd = json.loads(b.read_text())
        members = [lists[s] for s in bd.get("lists", []) if s in lists]
        nav = '<nav class="toc">' + "".join(
            f'<a class="chip" href="#{esc(x["stem"])}">{esc(x["data"].get("title", x["stem"]))}</a>'
            for x in members) + "</nav>"
        parts = []
        for x in members:
            d = x["data"]
            inner = render_list_body(d, heading_level="h3") if x["kind"] == "list" else \
                f'<p><a href="../{esc(x["href"])}">Open notes</a></p>'
            parts.append(
                f'<section class="list" id="{esc(x["stem"])}"><h2>{esc(d.get("title"))}</h2>'
                f'<p class="brief">{esc(d.get("brief"))}</p>{inner}'
                f'{notes_html(d.get("notes", []))}'
                f'<p class="stats"><a href="../{esc(x["href"])}">Open this list on its own</a></p></section>')
            x.setdefault("batches", []).append(b.stem)
        crumbs = '<div class="crumbs"><a href="../index.html">← All recommendations</a></div>'
        html_ = page(bd.get("title", b.stem), subtitle(bd) + f" · {len(members)} lists",
                     bd.get("brief", ""), "\n".join(parts), nav=nav,
                     notes=notes_html(bd.get("notes", [])), crumbs=crumbs)
        # links inside list bodies are absolute; only the list's own page links needed ../
        b.with_suffix(".html").write_text(html_)
        batches.append({"stem": b.stem, "href": f"batches/{b.stem}.html", "data": bd, "members": members})

    # 3. index
    by_day: dict[str, list[str]] = defaultdict(list)
    people = set()
    for b in batches:
        members_html = "".join(f'<li><a href="{esc(x["href"])}">{esc(x["data"].get("title"))}</a></li>'
                               for x in b["members"])
        text = " ".join([b["data"].get("title", ""), b["data"].get("brief", "")] +
                        [x["data"].get("title", "") for x in b["members"]])
        by_day[b["data"].get("date", STEM.match(b["stem"])[1] if STEM.match(b["stem"]) else "")].append(
            f'<div class="card" data-text="{esc(text.lower())}" data-for="" data-kind="batch">'
            f'<div class="kind">Batch · {len(b["members"])} lists</div>'
            f'<h3><a href="{esc(b["href"])}">{esc(b["data"].get("title"))}</a></h3>'
            f'<p class="note">{esc(b["data"].get("brief"))}</p><ol>{members_html}</ol></div>')
    for x in lists.values():
        d = x["data"]
        who = d.get("for") or ""
        if who:
            people.add(who)
        items, words = [], [d.get("title", ""), d.get("brief", ""), who]
        for p in picks_of(d):
            r = money(p.get("rrp")) if p.get("rrp") else ""
            words += [p.get("title", ""), p.get("author", "")]
            star = " ★" if p.get("start_here") else ""
            items.append(f'<li data-text="{esc((p.get("title", "") + " " + p.get("author", "")).lower())}">'
                         f'<b>{esc(p.get("title"))}</b>{star} — {esc(p.get("author"))} '
                         f'<span class="rrp-inline">{"RRP " + esc(r) if r else ""}</span></li>')
        kind = "List" if x["kind"] == "list" else "Notes (Markdown only)"
        inb = "".join(f' · in <a href="batches/{esc(s)}.html">batch</a>' for s in x.get("batches", []))
        by_day[d.get("date") or STEM.match(x["stem"])[1]].append(
            f'<div class="card" data-text="{esc(" ".join(words).lower())}" data-for="{esc(who)}" '
            f'data-kind="{x["kind"]}"><div class="kind">{kind}{" · for " + esc(who) if who else ""}{inb}</div>'
            f'<h3><a href="{esc(x["href"])}">{esc(d.get("title"))}</a></h3>'
            f'<p class="note">{esc(d.get("brief"))}</p>{"<ol>" + "".join(items) + "</ol>" if items else ""}</div>')

    days = "".join(f'<section class="day"><h2>{esc(day)}</h2>{"".join(cards)}</section>'
                   for day, cards in sorted(by_day.items(), reverse=True))
    n_picks = sum(len(picks_of(x["data"])) for x in lists.values())
    filters = ['<button class="on" data-f="all">All</button>', '<button data-f="batch">Batches</button>'] + \
        [f'<button data-f="for:{esc(p)}">For {esc(p)}</button>' for p in sorted(people)]
    idx = (TEMPLATES / "index.html").read_text()
    for k, v in {"{{CSS}}": css(), "{{TITLE}}": esc(ws.name.replace("-", " ")),
                 "{{STATS}}": f"{len(lists)} lists · {len(batches)} batches · {n_picks} picks",
                 "{{FILTERS}}": "".join(filters), "{{DAYS}}": days}.items():
        idx = idx.replace(k, v)
    out = rec / "index.html"
    out.write_text(idx)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print(build(Path(sys.argv[1]).expanduser().resolve()))
