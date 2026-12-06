# What `editioncrafter database` does, in plain terms

`editioncrafter database` reads **all** the TEI files and builds one small
database file that acts as the site's **catalogue and index**. It holds the
list of documents, the filters in the sidebar (designer, publisher, place,
language, motifs) and every tagged area on every page. The Tag Explorer
downloads this one file into the visitor's browser and does all its searching
there.

- **Reads from:** `data/processing_output/`, all the TEI files together
- **Writes to:** one file, e.g. `public/odt-dec-2026.sqlite`, named in
  `data/config.json` as `dbUrl`
- **Run it with:**
  ```bash
  editioncrafter database -f data/processing_output -o public/odt-jan-2027.sqlite
  ```
  (on a Mac, put `npx -y @cu-mkp/editioncrafter-cli@1.3.0-beta.8` in place of `editioncrafter`)

This is part of the EditionCrafter command-line tool, version `1.3.0-beta.8`.
The `1.3.0` release leaves out the document IDs the site needs.

<!-- toc -->
## Contents

- [What's in it](#whats-in-it)
- [Step by step](#step-by-step)
  - [1. Start a fresh file](#1-start-a-fresh-file)
  - [2. Go through the files one by one, in alphabetical order](#2-go-through-the-files-one-by-one-in-alphabetical-order)
  - [3. Close the file](#3-close-the-file)
- [What the site does with it](#what-the-site-does-with-it)
- [Things that can catch you out](#things-that-can-catch-you-out)
- [Where it fits](#where-it-fits)

<!-- tocstop -->

## What's in it

Think of it as a set of linked lists:

| List | One entry per… | Example |
|---|---|---|
| Documents | TEI file | `das_new_thierbüchlein`, "Das new Thierbüchlein" |
| Pages | image in a document | `f0003`, "Plate 2", its image address |
| Filter groups | kind of filter | Publisher · Languages · Locations · Designer · Printmaker · Tags (motifs) |
| Categories | branch of the motif tree | Animals → Birds |
| Tags | value in a filter group | the motif *tassel*; a designer; a language |
| Tagged areas | outlined area (zone) on a page | zone on page `f0003` of document *x* |
| Links | tag on a tagged area, or filter value on a document | *tassel* on that zone; *London* on that document |

## Step by step

### 1. Start a fresh file

If a file already exists at the output name, **it is deleted** without
asking. The tool creates the lists, then adds three filter groups that
every document can use: **Publisher**, **Languages** and **Locations**.

### 2. Go through the files one by one, in alphabetical order

For each file:

**a. The document's ID** is the file name. Strictly, it's everything in
the *path you typed* before the first `.`, which is why a path starting `./`
breaks it. This ID is what the site uses to find the document's folder in
`public/`, so it must match what `process` produced.

**b. The document's name** is the title in the header. **If a file has no
title, the whole run stops.** The database is left unfinished.

**c. The document's filters**, all read from the header:

| From the header | Becomes |
|---|---|
| Languages | the **Languages** filter |
| Designer, Printmaker (and any other `<respStmt>` role) | one filter group per role, e.g. **Designer** |
| Publisher | the **Publisher** filter |
| Place of publication | the **Locations** filter |
| Keywords (media, school, themes, other roles) | one filter group per keyword type |
| Author | **left out on purpose.** The tool says this was done for this project. |

Each value is identified by its Corpora link (`sameAs`), not by its spelling.
So the same person in two documents counts as one filter value.

A role filter group is identified by the role's Corpora link. This is why the
sidebar has **two "Printmaker" groups**: Corpora has two separate Printmaker
role records.

**d. The motif list** (from `<taxonomy>` in the header). Motif groups like
*Animals → Birds* become categories, and the motifs you can tag with become
tags. **The first file to mention a motif decides its name and its place in
the tree.** Later files' versions of that motif are ignored, even if they're
newer.

**e. The pages.** One entry per `<surface>`: its ID (`f0001`), label, image
address, size and position. A page with no label or no image is skipped,
with a message.

**f. The tagged areas.** For each zone that has tags (`ana="#monkey #tassel"`):
- the zone is recorded against its page
- each tag is looked up in the motif list by its ID. **If it isn't found,
  the tool prints `Tag #… not found in taxonomy element.` and leaves that tag
  off.** The zone is still recorded, just without that tag.

Zones without tags are ignored.

**g. Tagged text.** It does the same for tagged `<div>` and `<seg>` elements in
the transcription and translation. This project doesn't tag text at the
moment, so nothing comes from this step today.

### 3. Close the file

When the program finishes, the file is closed and ready to publish.

## What the site does with it

The Tag Explorer (`src/pages/index.astro` → `TagExplore`) downloads the
whole file, opens it in the browser, and from it:

- lists the documents, using **name** for display and **ID** to find the
  document at `/editioncrafter-odt/<ID>/iiif/manifest.json`
- builds the sidebar filters from the filter groups, categories and tags
- finds the pages and areas that match the chosen filters

## Things that can catch you out

1. **Unknown tags vanish quietly.** A tag in the TEI that isn't in the motif
   list is simply not searchable. The only sign is a `not found` line in the
   output, which doesn't contain the word "error". **On the current data
   this affects 452 tag uses across 61 motif IDs**, e.g. `#stud_round` (97
   times), `#mask` (76) and `#string` (55). The likeliest cause is motifs
   renamed or removed in Corpora after tagging. To list them:
   ```bash
   editioncrafter database -f data/processing_output -o /tmp/check.sqlite \
     | grep 'not found' | sort | uniq -c | sort -rn
   ```
2. **It overwrites the output file without asking.** Point `-o` at the live
   database and it's replaced. Use a new name for each build, which also
   gets around browser caching.
3. **A problem in one file can leave half a document behind.** If something in
   a file trips it up, such as a publisher or keyword without a Corpora link,
   or a page break pointing at a page that doesn't exist, it prints
   `Error processing <name>: …` and moves on. Whatever it had already added for
   that document **stays in the database**, so the document may appear
   with only some of its pages or tags.
4. **A missing title stops everything**, and leaves an unfinished database,
   possibly with `-wal`/`-shm` side files holding part of the data. Don't
   publish that. Fix the title and run again.
5. **"First file wins" for motifs.** If files carry different versions of the
   motif list, because some were updated and some weren't, the version in the
   alphabetically first file decides names and groupings. Run
   `update_motifs` or `update_tei` on all files so they agree.
6. **The ID must match `process` exactly.** `process` uses the file name with
   surrounding spaces trimmed. `database` uses everything before the first `.`
   and trims nothing. A file name containing a `.` or starting or ending with
   a space gets two different IDs, and that document breaks.
7. **Side files.** The database is written in a mode (WAL) that makes any
   program opening it, even just to look, create `-wal` and `-shm` files next
   to it. Delete them before committing.
8. **Duplicate motif groups in the file.** Each document adds its own copy of
   the top-level motif groups; the current file has 438 entries for 3 group
   names. The site only uses the first copy of each, so visitors don't see
   anything wrong. It's just extra size.
9. **(Only if text tagging starts.)** When attaching tagged text to a page,
   the tool looks the page up by its ID (`f0001`) **across all documents**,
   not within the current one. Tagged text would be filed under the first
   document's page of that number. Not a problem while only image areas are
   tagged.

## Where it fits

```
data/processing_output/ ─┬─▶ editioncrafter process  ─▶ public/<doc>/…            (what each document shows)
                         └─▶ editioncrafter database ─▶ public/odt-….sqlite        (the list, filters and tag search)
```

See [editioncrafter-process-explained.md](editioncrafter-process-explained.md)
for the other half, and the rebuild guides ([Codespaces](rebuild-codespaces.md),
[Mac](rebuild-mac.md)) for running both.
