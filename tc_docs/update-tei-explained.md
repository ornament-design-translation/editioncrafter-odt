# What `update_tei` does, in plain terms

`update_tei` takes the TEI files you have tagged in FairCopy and gives each one
an up-to-date **header**, the "catalogue card" at the top of the file, using
the current information in Corpora. It leaves your tagging alone. It also makes
a starter file for any print series in Corpora that you haven't supplied a file
for.

- **Reads from:** `data/for_processing/` (your tagged files) and the Corpora
  website
- **Writes to:** `data/processing_output/`, one file per series
- **Run it with:** `update_tei` in Codespaces, or `node bin/update.js` on a Mac,
  from the top folder of the repo. It takes no options.

The code is in `src/scripts/tei.mjs`, in the function `updateTEI`.

<!-- toc -->
## Contents

- [The idea in one picture](#the-idea-in-one-picture)
- [Step by step](#step-by-step)
  - [1. Check the input folder is there](#1-check-the-input-folder-is-there)
  - [2. Download everything from Corpora](#2-download-everything-from-corpora)
  - [3. Build the motif list](#3-build-the-motif-list)
  - [4. Go through every series in Corpora, one at a time](#4-go-through-every-series-in-corpora-one-at-a-time)
- [What it changes, and what it doesn't](#what-it-changes-and-what-it-doesnt)
- [Things that can catch you out](#things-that-can-catch-you-out)
- [Where it fits](#where-it-fits)
- [Related commands](#related-commands)

<!-- tocstop -->

## The idea in one picture

A TEI file has two main parts:

```
┌──────────────────────────────┐
│  HEADER   (title, designer,  │  ◀── update_tei throws this away and
│  publisher, place, date,     │      writes a new one from Corpora
│  holdings, languages, motif  │
│  list …)                     │
├──────────────────────────────┤
│  BODY     (pages, images,    │  ◀── update_tei copies this across
│  transcriptions, and the     │      exactly as it is
│  motif tags you added)       │
└──────────────────────────────┘
```

Swap the top, keep the bottom.

## Step by step

### 1. Check the input folder is there

If `data/for_processing/` doesn't exist, it stops straight away. An empty
folder is fine: you then get only starter files (see step 4).

### 2. Download everything from Corpora

It asks Corpora for complete lists of:

- **Series**: each printed book or set of prints, the thing each TEI file describes
- **Agents**: "this person played this role for this series", e.g. Designer, Publisher
- **People**
- **Holdings**: which museum or library has a copy, with its catalogue number and link
- **Languages**
- **Images**: every page or print, which series it belongs to and its order
- **Motifs**: the ornament vocabulary used for tagging

Corpora hands these out a page at a time, so the script keeps asking for the
next page until there are none left. This takes a while, and it needs a
working internet connection the whole time. If Corpora fails to answer, the
run stops.

### 3. Build the motif list

It turns the motif vocabulary into the tree that goes into every header, for
example *Animals → Birds → Eagle*. Only the bottom-level motifs (the ones you
can actually tag with) get a short ID, taken from the motif's label in Corpora.

If two motifs share a label, the second gets `_01` added, the third `_02`, and
so on. The script prints a warning when this happens.

This list is the same for every file. It's built once and reused.

### 4. Go through every series in Corpora, one at a time

The loop runs over **Corpora's series**, not over your files. For each series:

**a. Work out the file name.** The script takes the series title, lowercases
it, replaces spaces with `_`, and removes full stops and line breaks.
*"Das new Thierbüchlein"* becomes `das_new_thierbüchlein.xml`. It prints
`Updating <title>...`.

**b. Write the new header** from Corpora:

| Part of the header | What goes in it |
|---|---|
| Title | The series title |
| Author / Designer / Printmaker | People linked to the series in those roles, with links to their Corpora record and, if there is one, an outside authority record |
| Publisher, place, date | From the series record |
| Other roles | Listed as keywords |
| Media, school, themes | Listed as keywords |
| Holdings | Every institution holding a copy, gathered from the series' images: institution, catalogue link, catalogue number, description, permissions |
| Languages | Every language recorded on the series' images |
| Motifs | The full motif list from step 3 |

**c. Look in `data/for_processing/` for a file with that exact name.**

- **Found:** it keeps everything in your file except the old header, puts the
  new header in its place, and saves the result.
- **Not found:** it builds a **brand-new, untagged** file from Corpora:
  - one page for each of the series' images, in Corpora's order, numbered
    `f0001`, `f0002`, …
  - each image's address, looked up one image at a time, so this part is slow
  - the transcription and translation text recorded in Corpora, if any
  - no motif tags

**d. Save** to `data/processing_output/<name>.xml`, replacing any file already
there with that name.

That's it. The script doesn't print a summary at the end.

## What it changes, and what it doesn't

| | Updated from Corpora? |
|---|---|
| Header: title, people, publisher, place, date, holdings, languages, keywords | **Yes**, fully replaced |
| Motif list in the header | **Yes**, fully replaced |
| Your motif tags on the images | No, kept as they are |
| Transcription and translation text in a file you supplied | **No**. Corrections made in Corpora reach only brand-new starter files, never a file you supplied. |
| Anything you edited by hand in the header in FairCopy | **Lost**: the whole header is replaced |
| Files in `data/for_processing/` | Never changed. Only read. |

## Things that can catch you out

1. **The name has to match exactly.** If your file's name differs at all from
   what the script works out from the title, it isn't recognised, and the
   series gets an **untagged starter file instead, with no warning**. That
   includes a stray space, a different punctuation mark, or a letter like `ü`
   stored in a different Unicode form. Your tagged file is never touched, but
   the output doesn't contain your tags. The check in the rebuild guides
   compares tag counts before and after to catch this. (On a Mac the
   comparison ignores Unicode form, so that one case doesn't happen there;
   in Codespaces it does.)
2. **Changing a title in Corpora changes the file name.** The output for the
   renamed series no longer matches your old file. You get a starter file
   under the new name, and the old-named output stays behind, which means the
   document's web address changes too.
3. **Files the script doesn't recognise are ignored.** A file in
   `data/for_processing/` that matches no series produces nothing, and no
   message.
4. **Nothing is ever deleted from `data/processing_output/`.** If a series is
   removed or renamed in Corpora, its old output file stays and will still be
   published.
5. **A gap in Corpora can stop the whole run partway.** For example: a series
   linked to a person or role record that doesn't exist, or an image with a
   language that doesn't exist. Files already written stay written, and the
   rest are not updated. Check the end of the output to see which title it
   got to. A missing holding record is simply skipped.
6. **Odd characters in Corpora can produce a broken file.** Text is pasted
   into the header as-is. A title or name containing `&` or `<` gives a file
   that isn't valid XML and will fail later steps. Transcriptions get `&`
   handled, but not `<`.
7. **Renaming or reordering motifs in Corpora can break tags.** Tags in the
   body point at a motif's ID, e.g. `ana="#tassel"`, and the ID comes from the
   motif's label. Rename the motif and its old tags match nothing. Numbered
   IDs for repeated labels (`angel_01`, …) follow the order Corpora returns
   them in, so they can shift. See
   [update-motifs-explained.md](update-motifs-explained.md).
8. **Your file must already have a header.** The script finds the old header
   by looking for `<teiHeader` and `</teiHeader>`. If those are missing, the
   output is garbled. A file exported from FairCopy always has them.

## Where it fits

```
FairCopy ─▶ data/for_processing/ ─▶ update_tei ─▶ data/processing_output/ ─▶ editioncrafter process / database ─▶ public/ ─▶ website
```

What happens after `update_tei` is covered in
[rebuild-codespaces.md](rebuild-codespaces.md) and [rebuild-mac.md](rebuild-mac.md).

## Related commands

- **`update_motifs`**: replaces only the motif list in each header, and
  nothing else. Quicker, and it doesn't make starter files.
- **`generate_tei`**: makes fresh, untagged files from Corpora. Use it to
  start new series. Don't run it over tagged work: its output has no tags.
