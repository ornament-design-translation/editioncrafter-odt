# Rebuilding the site on a Mac

How to regenerate the published edition from tagged TEI on a local Mac clone.
The steps match the Codespaces version ([rebuild-codespaces.md](rebuild-codespaces.md)).
The differences come from two things: a Mac has none of the setup the
Codespace does, and macOS handles accented file names differently from Linux.

What gets rebuilt:

- `public/<doc>/`: one folder per document, holding its IIIF manifest and the
  HTML and TEI for each page
- `public/odt-<month>-<year>.sqlite`: the database the Tag Explorer reads,
  named in `data/config.json`

The GitHub Action that deploys the site does **not** do any of this. It only
runs `astro build` on what is committed.

<!-- toc -->
## Contents

- [How the data flows](#how-the-data-flows)
- [Mac-specific pitfalls](#mac-specific-pitfalls)
  - [Accented file names (Unicode normalization)](#accented-file-names-unicode-normalization)
  - [The CLI version](#the-cli-version)
  - [Other things](#other-things)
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
commit + push to main ──▶ GitHub Action ──▶ GitHub Pages (Linux)
```

Since 8 December 2026 the site is at **https://printexplorer.odtproject.org**,
served from the top of the domain. Old
`ornament-design-translation.github.io/editioncrafter-odt/…` links redirect there.

**A file's name is its document's URL.** `public/<name>/` and the database's
`local_id` both come from the file name in `data/processing_output/`. They must
match **byte for byte**, because GitHub Pages runs on Linux.

**Do not edit `public/` by hand.** The next rebuild overwrites it.

## Mac-specific pitfalls

### Accented file names (Unicode normalization)

Some letters can be stored two ways: `ü` as one character (NFC), or as `u`
followed by a combining umlaut (NFD). The 13 published documents with accented
names (e.g. `bossenbüchlein`) are stored as **NFD**.

- **macOS treats both forms as the same file; Linux and GitHub Pages do not.**
  A name can look right and work locally, then 404 once deployed.
- Files you copy in from elsewhere, such as a FairCopy export, Downloads or
  email, may arrive in either form. Copying one over an existing file can keep
  the old name's form, or change it, depending on how it was copied.
- Git by default converts file names to NFC on the Mac. That makes the
  repo's NFD files show up as "untracked" in `git status`. This repo needs:

  ```bash
  git config core.precomposeunicode false
  ```

  (already set in the clone at `~/Github/editioncrafter-odt`). With it, git
  records names exactly as they are on disk, so the checks in step 5 are what
  keep the forms consistent.

To list the form of every accented name in a folder:

```bash
python3 - data/processing_output <<'EOF'
import os, sys, unicodedata
for raw in sorted(os.listdir(os.fsencode(sys.argv[1]))):
    n = raw.decode()
    if unicodedata.normalize("NFC", n) != unicodedata.normalize("NFD", n):
        print("NFC" if unicodedata.is_normalized("NFC", n) else "NFD", n)
EOF
```

To switch a file to NFD to match the published names, rename it in two steps,
because a direct rename is a no-op on macOS:

```bash
python3 - "data/processing_output/bossenbüchlein.xml" <<'EOF'
import os, sys, unicodedata
p = sys.argv[1]; d, n = os.path.split(p)
os.rename(p, p + ".tmp")
os.rename(p + ".tmp", os.path.join(d, unicodedata.normalize("NFD", n)))
EOF
```

### The CLI version

The README's `npm install -g @cu-mkp/editioncrafter-cli` installs `1.3.0`
("latest"). That release writes a database **without** the `local_id` column,
and every document on the site then breaks. Use `1.3.0-beta.8`, the version the
Codespace installs. The commands below run it through `npx` with the version
pinned, so a different global install doesn't matter. To fix the global one
anyway:

```bash
npm install -g @cu-mkp/editioncrafter-cli@1.3.0-beta.8
```

### Other things

- **Node 18 or later.** The deploy uses Node 24. Check with `node --version`.
- **Database sidecar files.** The database uses WAL mode. Opening it in any
  SQLite program, even just to read it (DB Browser, `sqlite3`, Python),
  creates `-wal` and `-shm` files beside it. Delete them before committing;
  after a read-only open they hold nothing.
- **`.DS_Store`.** Finder writes these into folders it opens. One is already
  committed in `public/`. Don't add more.

## Steps

Run everything from the repo root.

### 1. Refresh the TEI (skip if `data/processing_output/` is already current)

Put the TEI files exported from FairCopy into `data/for_processing/`. Each file
must be named as the script names the series: the Corpora title, lowercased,
with spaces turned into `_` and periods removed. Easiest: **keep the name of
the file you took from `data/processing_output/`**.

```bash
node bin/update.js          # same as `update_tei`, without needing `npm link`
```

This fetches all the data from Corpora, so it takes a while. For every series it
writes `data/processing_output/<name>.xml`. If a matching file exists in
`data/for_processing/`, it keeps that file's tagged body. Otherwise it writes
a fresh, untagged file and prints no warning.

On a Mac, matching ignores Unicode form, so an NFC-named input still matches.
**The output file, though, may come out NFC or NFD**, depending on what was
already there. Check that tagging survived:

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

Then run the Unicode listing above on `data/processing_output` and make sure
every accented name is **NFD**.

### 2. Clear the old document folders

`process` adds files but never removes them:

```bash
for d in public/*/; do [ -f "$d/iiif/manifest.json" ] && rm -rf "$d"; done
```

### 3. Generate the document folders

```bash
npx -y @cu-mkp/editioncrafter-cli@1.3.0-beta.8 process \
  -f data/processing_output \
  -o public \
  -u https://printexplorer.odtproject.org
```

Use exactly this address: the site's own domain, with **no trailing `/`**.
A trailing `/` puts `//` into every address in the manifests, and the old
`github.io/editioncrafter-odt` address would point the texts back at the old
site.

### 4. Generate the database

```bash
DB=public/odt-jan-2027.sqlite
npx -y @cu-mkp/editioncrafter-cli@1.3.0-beta.8 database \
  -f data/processing_output -o "$DB" 2>&1 | tee /tmp/database.log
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

It must end with `OK`, and the `IDs with accented letters` line should show
only `NFD`. It compares the database and the folders byte for byte, which is
exactly what GitHub Pages will do. The Mac's own file lookup can't do that.

See which URLs change compared with the live database. An accented name that
switched form shows up here as one removed and one added:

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
npm install
npm run build && npm run preview
```

Open `http://localhost:4321/`. The document
list and tags come from your new database. **Transcription text does not**:
the manifests link to the live site, so you see the live text until you
deploy.

### 7. Commit and deploy

```bash
ls public/*.sqlite-*                   # delete any -wal/-shm files first
git add -A public data/config.json data/processing_output
git status
git commit -m "Rebuild site from processing_output"
git push
```

Pushing to `main` runs the *Deploy to GitHub Pages* Action.

### 8. Check the live site

After about 10 minutes (GitHub Pages caching):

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

This requests each URL using the name's exact bytes, which is the only way to
catch an NFC/NFD mismatch from a Mac.

## If something goes wrong

| Symptom | Likely cause |
|---|---|
| Accented files show as untracked in `git status` | `core.precomposeunicode` is `true` for this clone. Set it to `false`. |
| Works locally, one accented document 404s live | Its folder and database ID differ in Unicode form. Run `check_public.py`. |
| Tag Explorer shows nothing; console requests `/undefined/iiif/manifest.json` | Database built with CLI `1.3.0`. Rebuild with `1.3.0-beta.8`. |
| A document lost its tags | Its file in `data/for_processing/` wasn't matched by `update_tei` (step 1 check). |
| A document is missing or incomplete in the explorer | `database` logged `Error processing` for it. |
| A tag never shows up in search results | `database` logged `Tag #… not found` for it: the motif isn't in the motif list. |
| `-wal` / `-shm` files appear in `public/` | Something opened the database. Delete them. |
