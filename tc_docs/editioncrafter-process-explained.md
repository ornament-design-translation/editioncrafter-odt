# What `editioncrafter process` does, in plain terms

`editioncrafter process` turns each TEI file into a **folder of ready-made web
pieces**: the page images' details, the text cut up page by page, the
tag outlines, and an index file (the *manifest*) that tells the viewer where
everything is. The website reads these pieces. It never reads the TEI files
directly.

- **Reads from:** `data/processing_output/` (one TEI file per document)
- **Writes to:** `public/`, one folder per document
- **Run it with:**
  ```bash
  editioncrafter process -f data/processing_output -o public \
    -u https://ornament-design-translation.github.io/editioncrafter-odt
  ```
  (on a Mac, put `npx -y @cu-mkp/editioncrafter-cli@1.3.0-beta.8` in place of `editioncrafter`.
  See the [rebuild guides](rebuild-mac.md))

This is a separate program, the EditionCrafter command-line tool
(`@cu-mkp/editioncrafter-cli`, version `1.3.0-beta.8`), not code in this repo.

<!-- toc -->
## Contents

- [What comes out](#what-comes-out)
- [Step by step](#step-by-step)
  - [1. List the files](#1-list-the-files)
  - [2. Read the file and check its basic shape](#2-read-the-file-and-check-its-basic-shape)
  - [3. Convert the whole document to web form](#3-convert-the-whole-document-to-web-form)
  - [4. Go through each page image](#4-go-through-each-page-image)
  - [5. Write the manifest](#5-write-the-manifest)
  - [6. Save everything](#6-save-everything)
- [What it doesn't do](#what-it-doesnt-do)
- [Things that can catch you out](#things-that-can-catch-you-out)
- [Where it fits](#where-it-fits)

<!-- tocstop -->

## What comes out

For a TEI file called `das_new_thierbüchlein.xml`:

```
public/das_new_thierbüchlein/
├── iiif/manifest.json          ← the index the viewer opens first
├── tei/
│   ├── index.xml               ← the whole TEI file, copied as is
│   ├── transcription/
│   │   ├── index.xml           ← the whole transcription
│   │   ├── f0001.xml           ← just page 1's transcription
│   │   └── f0002.xml …
│   └── translation/ …          ← same, for the translation
└── html/                       ← the same set again, converted to web-page form
    ├── index.html
    ├── transcription/ …
    └── translation/ …
```

**The file name becomes the folder name, and the folder name is part of the
document's web address.** Nothing else decides it, not even the title.

## Step by step

### 1. List the files

Every `.xml` file in the folder you give it, one after another.

### 2. Read the file and check its basic shape

It checks three things. If any one fails, **the whole run stops**. Documents already
done stay done; the rest aren't processed:

- The file is valid XML.
- It has exactly one image section (`<facsimile>`).
- It has at least one text section (`<text>`), and that text contains at least one `<div>`.

### 3. Convert the whole document to web form

It turns the TEI into HTML that a browser can show. Each TEI element keeps
its name with `tei-` in front, so `<p>` becomes `<tei-p>`. Then it saves:

- the whole document, as TEI and as HTML
- each text section (transcription, translation) in full, as TEI and as HTML

### 4. Go through each page image

For every `<surface>` (one per page or print), in order:

**a. Image details.** It takes the label (e.g. *"Title Page"*), the image's
web address and the size. The size comes from the TEI, which this project
always sets to a placeholder of 1000 × 800.

**b. Holding details.** If a museum or library record in the header is marked
as belonging to this page, it attaches the institution, catalogue number and
link.

**c. That page's text.** For each text section, it finds the page-break
marker for this page (`<pb facs="#f0001"/>`) and cuts out everything up to
the next page break. That piece is saved as TEI and HTML, e.g.
`transcription/f0001.xml` and `.html`. If there's no page-break marker for
this page in a text section, that page simply has no text there.

**d. Tag outlines.** For every outlined area (`<zone>`) on the page, it records:
- the shape: a polygon if the zone has `points`, otherwise a rectangle from its corners
- the tags in its `ana` attribute, e.g. `#monkey #tassel`, **exactly as
  written**. Tags aren't checked against the motif list here.
- a copy of the page's transcription HTML (see "Things that can catch you out")

### 5. Write the manifest

A single file, `iiif/manifest.json`, in the standard IIIF format, listing every
page with its image, its tag outlines and links to its text pieces. Every link
is a full web address built from:

```
<the -u address> / <file name> / …
```

It also always adds a link to a sample glossary from another EditionCrafter
project (`cu-mkp.github.io/…/fr640…/glossary.json`). That link is built
into the tool and can't be turned off.

### 6. Save everything

Into `public/<file name>/`, creating folders as needed and replacing files of
the same name.

## What it doesn't do

| | |
|---|---|
| Use the database | No. The two commands are independent. |
| Check that tags exist in the motif list | No |
| Delete anything | **No.** Old files and folders stay (see below) |
| Use the document title | No. Only the file name is used. The title the site shows comes from the database. |
| Contact Corpora or any website | No. It works only from the files. |

## Things that can catch you out

1. **The file name is the web address.** Rename a file and the document moves
   to a new address. Accented letters must be stored the same way in the
   file name here and in the database. See the Unicode notes in
   [rebuild-mac.md](rebuild-mac.md).
2. **Old pieces are never removed.** If a document is renamed or dropped, its
   old folder stays in `public/` and is still published. The rebuild guides
   clear the old folders first for this reason.
3. **Hand edits in `public/` are overwritten** the next time it runs. Fix the
   text in the TEI instead.
4. **One bad file stops the run.** A file that isn't valid XML, has no
   image section, or has a text with no `<div>`, halts everything after it.
   The message names the file.
5. **The `-u` address is written into every file.** If it's wrong, every
   link in every manifest is wrong. If it ends in `/`, every address gets a
   `//`, which the current build has. Local previews also fetch the text from
   this address, which is why they show the live site's text.
6. **The manifests are big.** Each tag outline carries a full copy of its
   page's transcription, so a page with 40 outlines carries 40 copies. The
   current manifests come to about 30 MB in total, which slows the first
   load of each document.
7. **Text depends on page-break markers.** If a `<pb>` is missing, or its `facs`
   doesn't exactly match the page's ID, that page shows no text and nothing
   warns you.
8. **Misspelled tags pass through.** A zone tagged `#stud_round` keeps that tag
   in the manifest even if the motif list has no such entry. The `database`
   step reports these. This step does not.
9. **Image details are approximate.** Every image is described as JPEG at
   1000 × 800, whatever it really is. The viewer copes, because it asks the
   image server for the real thing.

## Where it fits

```
data/processing_output/ ─┬─▶ editioncrafter process  ─▶ public/<doc>/…            (what each document shows)
                         └─▶ editioncrafter database ─▶ public/odt-….sqlite        (the list, filters and tag search)
```

The two are run one after the other on the same files. The site needs both,
and they must agree on file names. Next: [editioncrafter-database-explained.md](editioncrafter-database-explained.md).
