# What `generate_tei` does, in plain terms

`generate_tei` makes **brand-new, untagged** TEI files from what's in
Corpora. These are starting points: you open them in FairCopy and add motif
tags. It never reads the contents of an existing TEI file, and nothing it
writes contains tags.

- **Reads from:** Corpora, plus, in the default mode, the *names* of the files
  in `data/for_processing/`
- **Writes to:** `data/processing_output/`
- **Run it with:** `generate_tei` in Codespaces, or `node bin/corpora.js` on a
  Mac, from the top folder of the repo

The code is in `bin/corpora.js` and in `pullData` and `writeFullTEI` in
`src/scripts/tei.mjs`.

> The repo README says the default mode looks at `data/processing_input`.
> It actually looks at **`data/for_processing/`**.

<!-- toc -->
## Contents

- [⚠️ The one thing to know](#️-the-one-thing-to-know)
- [Three ways to run it](#three-ways-to-run-it)
- [Step by step](#step-by-step)
  - [1. Decide which series to make](#1-decide-which-series-to-make)
  - [2. Download everything from Corpora](#2-download-everything-from-corpora)
  - [3. Pick out the matching series](#3-pick-out-the-matching-series)
  - [4. Build each file from scratch](#4-build-each-file-from-scratch)
  - [5. Save](#5-save)
- [Things that can catch you out](#things-that-can-catch-you-out)
- [Where it fits](#where-it-fits)

<!-- tocstop -->

## ⚠️ The one thing to know

**It replaces files in `data/processing_output/` with untagged versions.**
`data/processing_output/` is where `update_tei` and `update_motifs` put your
tagged work, and it's what the website is built from. If you run
`generate_tei` while tagged files are sitting there, the tagged versions of
those series are replaced by blank ones. Your files in
`data/for_processing/` are never touched, so you can recover by running
`update_tei` again.

## Three ways to run it

| Command | Which series it makes |
|---|---|
| `generate_tei` | One for each `.xml` file in `data/for_processing/`, **matched by file name** |
| `generate_tei -s "Das new Thierbüchlein"` | Just that one series, matched by title |
| `generate_tei --mode all` | Every series in Corpora |

The `-o` and `-p` options are accepted but ignored. The input and output
folders are fixed.

## Step by step

### 1. Decide which series to make

- **Default:** list the `.xml` files in `data/for_processing/`, drop the
  `.xml`, and print the list.
- **`-s "title"`:** turn the title you typed into a file name. That means
  lowercase it, swap spaces for `_`, and remove full stops.
- **`--mode all`:** all of them.

### 2. Download everything from Corpora

Series, agents (who did what), people, holdings, languages, images and the
motif list, a page at a time, the same as `update_tei`. This needs a working
internet connection throughout.

### 3. Pick out the matching series

For each series in Corpora, it works out the file name from its title, using
the same recipe as above. It keeps the series whose name is on the list from
step 1. **Series that don't match are skipped without a message.**

### 4. Build each file from scratch

For each chosen series it prints `Processing <title>...` and assembles:

**The header.** Exactly as `update_tei` writes it: title, designer, printmaker,
author, publisher, place, date, keywords, holdings, languages and the full
motif list. See [update-tei-explained.md](update-tei-explained.md).

**The pages.** One entry per image in the series, in Corpora's order, numbered
`f0001`, `f0002`, …, each with:
- its label
- its image address: the outside IIIF address if Corpora has one, otherwise
  Corpora's own image server, otherwise blank. Looking this up takes one
  request **per image**, so this is the slow part.
- a fixed placeholder size (1000 × 800), not the image's real size

**The text.** A transcription section and a translation section, each with
one block per image that has text in Corpora. The `&` character is escaped;
other special characters are not.

**No tags.** Motif tagging happens afterwards, in FairCopy.

### 5. Save

To `data/processing_output/<name>.xml`, replacing any file there with that
name.

## Things that can catch you out

1. **It overwrites tagged work.** See the warning above. Running it in the
   default mode with your tagged files in `data/for_processing/` replaces
   exactly those series' tagged output.
2. **Names are compared letter for letter, everywhere.** Matching happens
   inside the program, not in the file system, so the Mac gives no leeway
   here. For the default mode, a file name that differs from the
   title-derived name in any way is silently skipped: a stray space,
   different punctuation, a trailing `_`, or a `ü` stored in a different
   Unicode form. For `-s`, **typing an accented title on a keyboard often
   won't match**: keyboards produce one form of `ü`, and many Corpora titles
   use the other. Copy and paste the title from Corpora instead. If nothing is
   printed after the downloads, nothing matched.
3. **A gap in Corpora can stop the run partway.** For example, a series linked
   to a person, role or language record that doesn't exist. Files already
   written stay, the rest aren't made.
4. **Special characters can break the file.** A `&` or `<` in a title or name,
   or a `<` in a transcription, makes a file that isn't valid XML.
5. **Placeholder image sizes.** Every page is recorded as 1000 × 800. That's
   expected by the later steps, but it isn't the image's real size.
6. **A small bug with untranslated series.** If no image in a series has a
   translation, the code puts the empty placeholder *after* the translation
   section instead of inside it. That's still readable XML, but not valid
   TEI. None of the current files show it. FairCopy may tidy it on import.
7. **Nothing is deleted.** Files for series that no longer exist in Corpora
   stay in `data/processing_output/`.

## Where it fits

```
generate_tei ─▶ data/processing_output/ (untagged) ─▶ FairCopy: add tags ─▶ data/for_processing/
     ─▶ update_tei ─▶ data/processing_output/ (tagged) ─▶ editioncrafter process / database ─▶ public/
```

Typical use: a new series has been added in Corpora. Run
`generate_tei -s "<exact title>"`, take the new file from
`data/processing_output/` into FairCopy, tag it, then follow the normal
update and rebuild steps.
