---
name: present-list
description: Render a saved book shortlist as an HTML page (covers, RRP, prices, links to marketplaces) and open it in Chrome. Use on "show me in Chrome", "open the shortlist", "present it".
---

# Present a list in the browser

Turns a saved recommendation list into one page the user can browse: each pick with cover,
what/why, RRP, the prices found, and one-click links to marketplaces and Goodreads.

## Inputs

A list in the workspace: `recommendations/YYYY-MM-DD_<slug>.json` (the sidecar written by
`recommend`). Default: the newest one, or every list from the current session.

## Steps

1. Locate the workspace (`${CLAUDE_PLUGIN_ROOT}/references/workspace.md`).
2. If the list has only a `.md` (older lists), write its `.json` sidecar first, following
   `${CLAUDE_PLUGIN_ROOT}/references/shortlist-json.md`. Every pick needs `rrp`.
3. Render: `uv run --script "${CLAUDE_PLUGIN_ROOT}/scripts/render_shortlist.py" <list.json>`
   (no `uv`: `python3 -I` on the same path). It writes `<list>.html` next to the JSON and prints
   the path.
4. Open it in Chrome: `google-chrome --new-tab "file://<abs path>"` (or `xdg-open`, `open` on
   macOS). Claude in Chrome `navigate` to a `file://` URL works only if the extension has file
   access; the shell route always does.
5. Several lists at once: render each and open each in its own tab.
6. Commit the `.json` and `.html` with the list (workspace rule: log line, commit, push).

## Data storage

Writes `recommendations/*.json` and `recommendations/*.html` in the workspace.

## Notes

The page is static and self-contained; nothing is fetched except cover images. Never add to cart.
