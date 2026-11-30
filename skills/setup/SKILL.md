---
name: setup
description: Set up book-recs - create or connect the private reading workspace holding reading history, verdicts, wishlist and rec lists.
---

# Set up book-recs

Creates (or connects) the reading workspace and records where it is.

## Steps

1. Resolve the data folder:
   `CLAUDE_PLUGIN_DATA="${CLAUDE_PLUGIN_DATA}" PLUGIN_DATA_OVERRIDE="${user_config.data_dir}" bash "${CLAUDE_PLUGIN_ROOT}/scripts/overlay-paths.sh" dir`.
   If `~/.config/plugin-data.env` does not exist and a `public-private-overlay:data-pattern`
   skill is available, offer it once; otherwise accept the default the script prints.
2. If `config.yaml` already exists there and its `workspace:` folder has a `.book-recs` marker,
   report it and stop.
3. Ask one question: connect an existing folder, or create a new one? For a new one, propose a
   private GitHub repo (`gh repo create <owner>/<Name> --private`) unless the user wants a local
   folder only.
4. Create the layout from `${CLAUDE_PLUGIN_ROOT}/references/workspace.md`: marker `.book-recs`,
   `CLAUDE.md` (the rules section of that reference, adapted), `README.md`, `profile.md`
   (placeholder), `log.md`, `inventory/books.json`, `inventory/wishlist.json`,
   `inventory/gifts.json` (each `{"schema": "...", "items": []}`), and empty `people/`,
   `recommendations/`, `imports/raw/`, `imports/processed/` (with `.gitkeep`).
5. Write `config.yaml` in the data folder:
   ```yaml
   workspace: <absolute path to the workspace>
   reader: <first name, used in prose>
   home_country: <ISO code; decides which bookshops to check and where delivery dates apply>
   marketplaces: [amazon.com]   # order to check in find-copy
   formats: [paperback, hardcover]   # preferred, in order; add kindle/audiobook if wanted
   scope_defaults:                   # standing preferences (skill preferences); unset keys are asked per search
     budget: null                    # e.g. {max: 30, currency: USD, per: book}
     recency: null                   # e.g. {since: 2022, strength: strong}
     need_by: null
     deliver_to: null                # e.g. {address: "Storrs, CT", final: "Jerusalem"}
   ```
   Ask only for what you cannot infer; `formats` defaults as shown.
6. Commit and push the workspace if it is a git repo. Offer `import-history` next.

## Data storage

Writes `config.yaml` in the plugin's data folder (resolved by `scripts/overlay-paths.sh`) and the
workspace files at the path the user chose. Nothing else.
