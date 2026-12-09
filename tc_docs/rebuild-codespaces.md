# Rebuilding the site in GitHub Codespaces

How to regenerate the published edition from tagged TEI, working in a
Codespace on this repo. (Working on a Mac instead? See
[rebuild-mac.md](rebuild-mac.md).)

What gets rebuilt:

- `public/<doc>/`: one folder per document, holding its IIIF manifest and the
  HTML and TEI for each page
- `public/odt-<month>-<year>.sqlite`: the database the Tag Explorer reads,
  named in `data/config.json`

The GitHub Action that deploys the site does **not** do any of this. It only
runs `astro build` on what is committed. The rebuild is done by hand and the
result is committed.

<!-- toc -->
## Contents

- [How the data flows](#how-the-data-flows)
- [What the Codespace sets up for you](#what-the-codespace-sets-up-for-you)
- [Steps](#steps)
  - [1. Refresh the TEI (skip if `data/processing_output/` is already current)](#1-refresh-the-tei-skip-if-dataprocessing_output-is-already-current)
  - [2. Clear the old document folders](#2-clear-the-old-document-folders)
  - [3. Generate the document folders](#3-generate-the-document-folders)
  - [4. Generate the database](#4-generate-the-database)
  - [5. Verify](#5-verify)
  - [6. Preview](#6-preview)
  - [7. Commit and deploy](#7-commit-and-deploy)
  - [8. Check the live site](#8-check-the-live-site)
- [If something goes wrong](#if-something-goes-wrong)

<!-- tocstop -->

## How the data flows

```
FairCopy (tagging) ──▶ data/for_processing/*.xml
      │  update_tei: refreshes each header from Corpora, keeps the tagged body
      ▼
data/processing_output/*.xml          ◀── the source of the site
      │  editioncrafter process   ──▶ public/<doc>/…
      │  editioncrafter database  ──▶ public/odt-<month>-<year>.sqlite
      ▼
commit + push to main ──▶ GitHub Action ──▶ GitHub Pages
```

Since 8 December 2026 the site is at **https://printexplorer.odtproject.org**,
served from the top of the domain. Old
`ornament-design-translation.github.io/editioncrafter-odt/…` links redirect there.

**A file's name is its document's URL.** `public/<name>/` and the database's
`local_id` both come from the file name in `data/processing_output/`, and they
must match byte for byte. Renaming a file changes its URL.

**Do not edit `public/` by hand.** The next rebuild overwrites it. Fix the
text in the TEI instead.

## What the Codespace sets up for you

`.devcontainer/devcontainer.json` installs the right CLI version,
`@cu-mkp/editioncrafter-cli@1.3.0-beta.8`, and runs `npm link`, which makes
`update_tei`, `update_motifs` and `generate_tei` available as commands. To
confirm:

```bash
npm ls -g @cu-mkp/editioncrafter-cli      # must say 1.3.0-beta.8
which update_tei
```

Do not upgrade the CLI to `1.3.0` ("latest"). That release writes a database
without the `local_id` column, and every document on the site then breaks.

## Steps

Run everything from the repo root (`/workspaces/editioncrafter-odt`).

### 1. Refresh the TEI (skip if `data/processing_output/` is already current)

Upload the TEI files exported from FairCopy into `data/for_processing/`.
To upload, drag them onto that folder in the Explorer.

Each file must be named exactly as the script names the series: the Corpora
title, lowercased, with spaces turned into `_` and periods removed. Easiest:
**keep the name of the file you downloaded from `data/processing_output/`**.

```bash
update_tei
```

This fetches all the data from Corpora, so it takes a while. For every series in
Corpora it writes `data/processing_output/<name>.xml`:

- If `data/for_processing/<name>.xml` exists, the script keeps its body,
  including the tags, and replaces only the header.
- **If it doesn't exist, the script writes a fresh, untagged file.** It prints
  no warning. On Linux, "exists" means byte for byte: a file whose name looks
  identical but differs in Unicode form, or has a stray character, counts as
  missing, and its tagging is replaced.

Check that no tagging was lost:

```bash
python3 - <<'EOF'
import os
src, out = "data/for_processing", "data/processing_output"
for f in sorted(os.listdir(src)):
    if not f.endswith(".xml"):
        continue
    a = open(os.path.join(src, f), encoding="utf-8").read().count("<zone")
    p = os.path.join(out, f)
    if not os.path.exists(p):
        print("NO OUTPUT (name doesn't match any Corpora series):", f)
        continue
    b = open(p, encoding="utf-8").read().count("<zone")
    print("OK  " if a == b else "LOST", f, a, "->", b)
EOF
```

Every line must start with `OK`. For a `NO OUTPUT` file, rename it to match
the file Corpora produced in `data/processing_output/` and run again.

Also remove any file in `data/processing_output/` for a series that no longer
exists in Corpora. Everything in that folder gets published.

### 2. Clear the old document folders

`process` adds files but never removes them, so start from empty:

```bash
for d in public/*/; do [ -f "$d/iiif/manifest.json" ] && rm -rf "$d"; done
```

This removes only folders that contain a manifest. The logos and `.sqlite`
files stay.

### 3. Generate the document folders

```bash
editioncrafter process \
  -f data/processing_output \
  -o public \
  -u https://printexplorer.odtproject.org
```

Use exactly this address: the site's own domain, with **no trailing `/`**.
A trailing `/` puts `//` into every address in the manifests, and the old
`github.io/editioncrafter-odt` address would point the texts back at the old
site.

### 4. Generate the database

Use a new file name. That also stops browsers from using a cached copy of the
old database.

```bash
DB=public/odt-jan-2027.sqlite
editioncrafter database -f data/processing_output -o "$DB" 2>&1 | tee /tmp/database.log
grep -iE 'error|skipped|no title' /tmp/database.log     # must print nothing
grep 'not found' /tmp/database.log | sort | uniq -c | sort -rn   # tags that won't be searchable
```

`database` does not stop on a bad file. It logs
`Error processing <name>: …` and moves on, and **whatever it had already added
for that document stays in the database**, so the document can appear
incomplete. Fix the file and run again. (The one exception: a file with no
title stops the whole run and leaves an unfinished database.)

`Tag #… not found in taxonomy element.` lines are tags used in the TEI that
aren't in the motif list. Those tags aren't searchable on the site. The
December 2026 build already has 452 of these, across 61 motif IDs. Compare
your counts with that rather than expecting none. See
[editioncrafter-database-explained.md](editioncrafter-database-explained.md).

Pass the folder exactly as written above: a `.` anywhere in the input path,
such as `./data/…`, breaks the document IDs.

Then point the site at it in `data/config.json`:

```json
"dbUrl": "/odt-jan-2027.sqlite",
```

### 5. Verify

```bash
python3 bin/check_public.py public "$DB" \
  https://printexplorer.odtproject.org
```

It must end with `OK`. It checks that every document in the database has a
folder and the reverse, that no ID is empty or duplicated, that every page
the manifests link to exists, and that there are no `-wal`/`-shm` files.

See which URLs change compared with the live database:

```bash
python3 - "$DB" <<'EOF'
import sqlite3, sys
q = "select local_id from documents"
ids = lambda p: {r[0] for r in sqlite3.connect(f"file:{p}?mode=ro&immutable=1", uri=True).execute(q)}
old, new = ids("public/odt-dec-2026.sqlite"), ids(sys.argv[1])
print("removed (these URLs stop working):", sorted(old - new))
print("added:", sorted(new - old))
EOF
```

Replace `odt-dec-2026.sqlite` with whatever `data/config.json` named before
your change.

### 6. Preview

```bash
npm run build && npm run preview
```

When Codespaces offers to open the forwarded port, open it. The document list and tag filters
come from your new database. **Transcription text does not**: the manifests
link to the live site, so you see the live text until you deploy.

### 7. Commit and deploy

```bash
git add -A public data/config.json data/processing_output
git status
git commit -m "Rebuild site from processing_output"
git push
```

Pushing to `main` runs the *Deploy to GitHub Pages* Action. Old databases in
`public/` are deployed too. Delete any you no longer need in the same commit.

### 8. Check the live site

GitHub Pages caches files briefly (about 10 minutes). After that:

```bash
python3 - "$DB" <<'EOF'
import sqlite3, sys, urllib.parse, urllib.request
BASE = "https://printexplorer.odtproject.org"
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro&immutable=1", uri=True)
bad = 0
for (i,) in con.execute("select local_id from documents"):
    url = f"{BASE}/{urllib.parse.quote(i)}/iiif/manifest.json"
    try:
        urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20)
    except Exception as e:
        bad += 1
        print("FAIL", i, e)
print("failures:", bad)
EOF
```

## If something goes wrong

| Symptom | Likely cause |
|---|---|
| Tag Explorer shows nothing; console requests `/undefined/iiif/manifest.json` | Database built with CLI `1.3.0` (no `local_id`). Rebuild with `1.3.0-beta.8`. |
| One document 404s, the rest work | Its name differs between the database and its folder in `public/`; `check_public.py` will show it. Often a Unicode-form difference in an accented name. |
| A document lost its tags | Its file in `data/for_processing/` wasn't matched by `update_tei` (step 1 check). |
| A document is missing or incomplete in the explorer | `database` logged `Error processing` for it. |
| A tag never shows up in search results | `database` logged `Tag #… not found` for it: the motif isn't in the motif list. |
| Old text still showing after deploy | Caching. Wait about 10 minutes and hard-refresh. |
