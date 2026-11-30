---
name: present-list
description: Show book recommendations in Chrome - render a list or batch as HTML (covers, RRP, prices, marketplace links) and rebuild the local explorer (index of every list by date, with search). Use on "show me in Chrome", "open the shortlist", "open the explorer", "present it".
---

# Present lists in the browser

The workspace's `recommendations/` folder is a small static site, rebuilt from the JSON files:

| Page | From | What |
|---|---|---|
| `recommendations/index.html` | everything | Explorer: every list and batch grouped by date, live search over titles, authors and briefs, filters (batches, per person) |
| `recommendations/<list>.html` | `<list>.json` | One list: each pick with cover, what/why, RRP, prices, marketplace and Goodreads links |
| `recommendations/batches/<batch>.html` | `batches/<batch>.json` | Several lists on one page with a jump bar (skill `batch-recommend`) |

Lists with only a `.md` (older ones) appear in the index linked to the Markdown.

## Steps

1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`).
2. If a list to show has only a `.md`, write its `.json` sidecar first
   (`${CLAUDE_PLUGIN_ROOT}/references/shortlist-json.md`). Every pick needs `rrp`.
3. Rebuild the whole site (cheap, stdlib only):
   `uv run --script "${CLAUDE_PLUGIN_ROOT}/scripts/build_site.py" <workspace>`
   (no `uv`: `python3 -I` on the same path). One list only, outside a workspace:
   `scripts/render_shortlist.py <list.json> [out.html]`.
4. Open what was asked for, default the new list or batch, else the index:
   `google-chrome --new-tab "file://<abs path>"` (or `xdg-open`; `open` on macOS). The Claude in
   Chrome extension refuses `file://` URLs; to look at a page yourself, serve the folder with
   `python3 -m http.server --bind 127.0.0.1 <port>` and navigate there, then stop the server.
5. Commit the generated `.html` with the lists (workspace rule: log line, commit, push). Never
   hand-edit generated HTML; change the JSON or the templates and rebuild.

## Data storage

Writes `recommendations/*.html`, `recommendations/batches/*.html`, `recommendations/index.html`
(and missing `.json` sidecars) in the workspace.

## Notes

Templates: `${CLAUDE_PLUGIN_ROOT}/templates/` (`shortlist.html` for list and batch pages,
`index.html` for the explorer, `style.css` shared and inlined, so every page is self-contained).
Nothing is fetched at view time except cover images (Open Library). Never add to cart.
