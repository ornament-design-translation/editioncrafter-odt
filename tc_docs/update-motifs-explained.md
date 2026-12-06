# What `update_motifs` does, in plain terms

`update_motifs` refreshes **only the motif list**, the ornament vocabulary
stored in each TEI file's header, using the current list in Corpora.
Everything else in the file stays as it is: title, people, holdings, pages,
transcriptions and your tags.

It's the light version of [`update_tei`](update-tei-explained.md). Use it
when the vocabulary has changed in Corpora but nothing else needs updating.

- **Reads from:** `data/for_processing/` (your tagged files) and Corpora's
  motif list
- **Writes to:** `data/processing_output/`, a file with the same name for each
  input
- **Run it with:** `update_motifs` in Codespaces, or `node bin/motifs.js` on a
  Mac, from the top folder of the repo

The code is in `bin/motifs.js` and in `updateMotifsAll`, `updateMotifs` and
`writeMotifs` in `src/scripts/tei.mjs`.

<!-- toc -->
## Contents

- [The idea in one picture](#the-idea-in-one-picture)
- [Step by step (whole-folder mode, the usual way)](#step-by-step-whole-folder-mode-the-usual-way)
  - [1. Check the input folder is there](#1-check-the-input-folder-is-there)
  - [2. Download the motif list from Corpora](#2-download-the-motif-list-from-corpora)
  - [3. Build the motif list](#3-build-the-motif-list)
  - [4. Go through every file in `data/for_processing/`](#4-go-through-every-file-in-datafor_processing)
- [Other ways to run it](#other-ways-to-run-it)
- [What it changes, and what it doesn't](#what-it-changes-and-what-it-doesnt)
- [Things that can catch you out](#things-that-can-catch-you-out)
- [Where it fits](#where-it-fits)

<!-- tocstop -->

## The idea in one picture

```
┌──────────────────────────────┐
│  HEADER                      │
│    title, people, holdings … │  ◀── kept
│    motif list                │  ◀── removed, and a fresh one from Corpora
│                              │      added at the end of the header
├──────────────────────────────┤
│  BODY  (pages, text, tags)   │  ◀── kept
└──────────────────────────────┘
```

## Step by step (whole-folder mode, the usual way)

### 1. Check the input folder is there

If `data/for_processing/` doesn't exist, it stops.

### 2. Download the motif list from Corpora

Only the motifs. That's much less than `update_tei` downloads, so this is
quick.

### 3. Build the motif list

The same way `update_tei` does. The motifs form a tree, for example
*Animals → Birds → Eagle*. Each bottom-level motif gets a short ID taken from
its label in Corpora, such as `tassel`. If labels repeat, the copies get `_01`,
`_02` and so on, and a warning is printed. **These IDs are what your tags
point at**: a tag in the body looks like `ana="#tassel"`.

### 4. Go through every file in `data/for_processing/`

This time the loop is over **your files**, not over Corpora's series. So file
names don't have to match anything, and no starter files are made. For each
file (`.keep` is skipped):

1. Check it's an `.xml` file. If not, **the whole run stops** (see below).
2. Print `Processing file <name>`.
3. If the header already has a motif section (`<encodingDesc>…</encodingDesc>`),
   cut it out.
4. Put the new motif list in at the very end of the header.
5. Save to `data/processing_output/<same name>`, replacing any file already
   there.

## Other ways to run it

- **One file:** `update_motifs -f path/to/file.xml`. Add `-o other/folder` to
  save somewhere other than `data/processing_output/`.
- **A different input folder:** `update_motifs -p path/to/folder`.
  The output still goes to `data/processing_output/`. In this mode `-o` is
  ignored because of a bug in `bin/motifs.js`.

## What it changes, and what it doesn't

| | Changed? |
|---|---|
| Motif list in the header | **Yes**, replaced with Corpora's current list |
| Everything else in the header | No |
| Pages, transcriptions, translations | No |
| Your tags | No, **but what they point at can change** (see below) |
| Files in `data/for_processing/` | Never changed. Only read. |

## Things that can catch you out

1. **Renaming a motif in Corpora breaks its tags.** Tags point at the motif's
   ID, which comes from its label. Change *tassel* to *tassels* in Corpora and
   the new list has `tassels`, while the tags in your files still say
   `#tassel`. Nothing warns you, and those tags no longer match anything.
2. **Numbered IDs can move.** When labels repeat, the numbering (`angel`,
   `angel_01`, …) follows the order Corpora returns the motifs in. Adding or
   reordering a duplicate in Corpora can shift the numbers, so existing
   `#angel_01` tags then point at a different motif. The current list has
   numbered IDs, e.g. `angel_01`, `horn_01`, `atlantid_01`.
3. **One stray file stops the run.** Any file in `data/for_processing/` that
   isn't `.xml` and isn't `.keep` stops everything, including a Mac's hidden
   `.DS_Store`, a `.txt` note, or a backup. Files processed before it are
   saved; the rest are not.
4. **The whole `<encodingDesc>` is replaced, not just the motifs.** If FairCopy
   or anyone else put other declarations in that section, they're lost. Only
   the first `<encodingDesc>` is removed. A file with more than one would come
   out garbled.
5. **The motif list goes at the very end of the header.** That's fine for
   files from this project's scripts. If a header ends with a change log
   (`<revisionDesc>`), the list lands after it, which TEI doesn't allow. No
   current file has one.
6. **Nothing else in the header is refreshed.** If titles, people or holdings
   changed in Corpora too, use `update_tei`. It also replaces the motif list.

## Where it fits

```
FairCopy ─▶ data/for_processing/ ─▶ update_motifs ─▶ data/processing_output/ ─▶ editioncrafter process / database ─▶ public/
```

Use **either** `update_motifs` **or** `update_tei` on a batch, not both. Both
write to the same output files. `update_tei` does everything
`update_motifs` does, and more.
