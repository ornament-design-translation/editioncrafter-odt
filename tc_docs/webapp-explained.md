# How the EditionCrafter web app works, and where it fails

This covers what happens in a visitor's browser on the live site: what the app
loads, in what order, what it needs from this repo, and the faults that
matter most.

The site is a thin Astro wrapper (`src/pages/index.astro`). Everything
described here is the **`@cu-mkp/editioncrafter` package, version
`1.3.1-beta.11`** (pinned in `package.json`), used in its *Tag Explorer* mode
because `data/config.json` has `"tagExplorer": "true"`. Findings come from
reading that package's source and from checking the live data in `public/`
(December 2026). Each fault says whether it was **tested** or **read from
the code**.

<!-- toc -->
## Contents

- [What it needs](#what-it-needs)
- [What happens when someone visits](#what-happens-when-someone-visits)
  - [1. The page loads](#1-the-page-loads)
  - [2. The database](#2-the-database)
  - [3. The up-front load (the slow part)](#3-the-up-front-load-the-slow-part)
  - [4. The sidebar](#4-the-sidebar)
  - [5. Opening a page](#5-opening-a-page)
- [The files in each document folder, and which ones are used](#the-files-in-each-document-folder-and-which-ones-are-used)
  - [Where the files are](#where-the-files-are)
  - [What the viewer does with each file](#what-the-viewer-does-with-each-file)
- [Critical faults](#critical-faults)
  - [1. One failed request stops the viewer for the rest of the visit (tested)](#1-one-failed-request-stops-the-viewer-for-the-rest-of-the-visit-tested)
  - [2. Every visit downloads everything before showing anything (read from the code; sizes measured)](#2-every-visit-downloads-everything-before-showing-anything-read-from-the-code-sizes-measured)
  - [3. Broken image data from Corpora (tested)](#3-broken-image-data-from-corpora-tested)
  - [4. Every thumbnail is distorted (read from the code; image sizes tested)](#4-every-thumbnail-is-distorted-read-from-the-code-image-sizes-tested)
  - [5. 452 motif tags are invisible to search (tested)](#5-452-motif-tags-are-invisible-to-search-tested)
  - [6. Outside services needed on every visit (read from the code)](#6-outside-services-needed-on-every-visit-read-from-the-code)
- [Smaller problems (read from the code)](#smaller-problems-read-from-the-code)
- [What would help most](#what-would-help-most)

<!-- tocstop -->

## What it needs

| Input | Where | What it's used for |
|---|---|---|
| `data/config.json` | built into the page | `dbUrl` (which database), `baseURL` (where document folders live), `transcriptionTypes` (must match the TEI `<text xml:id>`s: `transcription`, `translation`), `documentName` |
| The database | `public/odt-dec-2026.sqlite` (1.1 MB) | Document list, sidebar filters, thumbnails, which pages carry which tags |
| One folder per document | `public/<local_id>/` | `iiif/manifest.json` (pages, images, tag outlines, links to text), `html/index.html` (motif names), `html/…/f0001.html` + `tei/…/f0001.xml` (each page's text) |
| sql.js | `cdnjs.cloudflare.com` | The code that lets the browser read the database |
| Image servers | iiif.micr.io, V&A, Corpora, TAMU, the Met | Every image and thumbnail |

**The links between them.** The database's `local_id` must equal the folder
name, byte for byte. Each manifest holds **full production URLs** to its own
text files, so the text always comes from the live site.

## What happens when someone visits

```
1. Page loads ──▶ 2. Database ──▶ 3. EVERYTHING else, one by one ──▶ viewer appears
                                                                        │
                    4. Sidebar: browse / filter ◀───────────────────────┤
                                                                        │
                    5. Open a page: image info + text ─────────────────▶ page shown
```

### 1. The page loads
Astro serves a static page. The Tag Explorer is a React component that only
runs in the browser.

### 2. The database
It downloads the whole `.sqlite` file named in `dbUrl`, fetches the sql.js
engine from cdnjs, and opens the database in memory. From the `documents`
list it makes one entry per document, pointing at
`/editioncrafter-odt/<local_id>/iiif/manifest.json`.

### 3. The up-front load (the slow part)
With more than one document configured, the viewer switches to
multi-document mode. The address bar starts at `#/` and is immediately sent
to `#/ec`, which tells the viewer to load its documents. It then, **one
request at a time**:

1. downloads **every document's manifest**: 152 files, 30 MB (about 4.7 MB
   compressed)
2. downloads **every document's full HTML** (152 files, 28 MB, about 5.4 MB
   compressed), only to read the motif names out of it

**The viewing area shows nothing until step 1 is complete for all 152
documents.**

### 4. The sidebar
Opening the drawer lists every document from the database. Expanding one shows
its page thumbnails, which are requested straight from the image servers.
*Filter* lists every filter group (Designer, Printmaker, Publisher, Languages,
Locations, Tags/motifs), with counts. Choosing filters narrows the list to
documents and pages that have **all** the chosen values.

### 5. Opening a page
Clicking a thumbnail's *insert left* or *insert right* changes the address
to e.g. `#/ec/caryatidum_f0003/f/-1/g`. The viewer then:

1. asks that image's server for its `info.json` (size and zoom levels)
2. downloads that page's transcription and translation (HTML and XML) from
   the production site
3. shows the zoomable image with the tagged outlines drawn on it, and
   highlights the outlines that match the selected motifs

The address, including selected tags (`?tagsLeft=…`), can be bookmarked or
shared. It contains the document's `local_id`, so **renaming a document
breaks shared links**.

## The files in each document folder, and which ones are used

`editioncrafter process` writes every piece of text **twice**, in two formats:

- **TEI (`.xml`)**: the scholarly source format. Browsers can't display it
  directly.
- **HTML (`.html`)**: the same content converted so a browser can style it. Each
  TEI element keeps its name with `tei-` in front (`<p>` → `<tei-p>`), so the
  structure is kept and only the format changes.

It also writes the text at **three levels**: the whole document, each whole
text (transcription, translation), and each page.

### Where the files are

For a document whose `local_id` is `<doc>`, in the repo:

```
public/<doc>/
├── iiif/manifest.json
├── tei/
│   ├── index.xml                     ← whole document, TEI
│   ├── <text>/index.xml              ← one whole text, TEI
│   └── <text>/<page>.xml             ← one page of one text, TEI
└── html/
    ├── index.html                    ← whole document, HTML
    ├── <text>/index.html             ← one whole text, HTML
    └── <text>/<page>.html            ← one page of one text, HTML
```

- `<doc>`: the TEI file name without `.xml`, e.g. `caryatidum`
- `<text>`: the `xml:id` of each `<text>` element in the TEI: `transcription`
  and `translation` in this project
- `<page>`: the `xml:id` of each `<surface>`, usually `f0001`, `f0002`, …, but
  whatever the TEI says (e.g. `caryatidum` uses `f000`)

On the live site each path is served at
`https://ornament-design-translation.github.io/editioncrafter-odt/<doc>/…`.
For example, `public/a_book_of_ornaments_useful_for_jewellers/html/transcription/f0001.html` is
`https://ornament-design-translation.github.io/editioncrafter-odt/a_book_of_ornaments_useful_for_jewellers/html/transcription/f0001.html`.
(The manifests currently spell these addresses with a double slash,
`…/editioncrafter-odt//a_book_of_ornaments_useful_for_jewellers/…`, which the server accepts.)

A page with no transcription or translation in the TEI has no
`<text>/<page>.*` files for that text.

### What the viewer does with each file

| Path (in `public/`) | Contents | Used by the viewer? |
|---|---|---|
| `<doc>/iiif/manifest.json` | Pages, images, tag outlines, and links to the page files below | **Yes, at startup**, for all 152 documents |
| `<doc>/html/index.html` | The whole TEI file, header included, as HTML (e.g. 812 KB for `caryatidum`) | **Yes, at startup**, for all 152 documents, but **only to read the motif names** from the header's motif list |
| `<doc>/tei/index.xml` | An exact copy of the source TEI file (680 KB for `caryatidum`) | **No** |
| `<doc>/tei/<text>/index.xml` | One whole text, TEI | **No** |
| `<doc>/html/<text>/index.html` | One whole text, HTML | **No** |
| `<doc>/html/<text>/<page>.html` | One page's text, HTML | **Yes, when that page is opened.** This is the text shown beside the image |
| `<doc>/tei/<text>/<page>.xml` | The same page's text, TEI | **Yes, when that page is opened.** Shown when the pane is switched to its XML view |

For each page, then, the HTML is for reading and the XML is the "show me the
source" view. The manifest links to both, by full address, under each page's
annotations.

Points to note:

- **Unused files are still generated.** `<doc>/tei/index.xml` and the
  whole-text `<doc>/tei/<text>/index.xml` / `<doc>/html/<text>/index.html` are
  never requested by the viewer. They are harmless, add nothing to load time,
  and could serve as a download of the source.
- **`<doc>/html/index.html` is the expensive one.** It makes up most of the
  28 MB HTML part of the startup download (fault 2). Every document's header
  carries the same motif list, so each visit downloads 152 copies of one
  vocabulary just to learn the motif names. The database already holds those
  names, so the viewer could read them from there. That would be a change
  to the EditionCrafter package.
- **The whole-document files include the header**, so the motif list inside
  `<doc>/tei/index.xml` and `<doc>/html/index.html` goes out of date exactly
  as the TEI file's does.
- **Hand edits are overwritten.** All of these are regenerated from the TEI
  on every rebuild. Edit the TEI, not these files.

## Critical faults

### 1. One failed request stops the viewer for the rest of the visit (tested)

Loading is run by a background task (redux-saga). None of its network requests
check for errors. If one fails, the error stops that background task
**permanently**: later navigation is ignored until the page is reloaded.

*Tested:* a copy of the app's structure built on the same library:

```
handling /ec/good_page      → loaded
handling /ec/bad_page       → SAGA DIED: "<!DOCTYPE "... is not valid JSON
handling /ec/another_good   → (never runs)
```

What triggers it:
- **Any one of the 152 manifests is missing or broken.** Because all of them
  load before anything is shown (step 3), the viewer stays blank for **every
  visitor**. Things that cause this: a document folder missing from
  `public/`, a `local_id` whose Unicode form differs from its folder
  (see [rebuild-mac.md](rebuild-mac.md)), or a temporary network error.
- **Opening any page whose image server doesn't answer**, which already
  happens on every Met image (fault 3). The viewer then stops responding
  until reload.

### 2. Every visit downloads everything before showing anything (read from the code; sizes measured)

About **58 MB (about 10 MB compressed) in 304 requests, made one after
another**, before the viewer appears. This grows with every document added.
On a slow connection or a phone, the main view may stay empty for a long
time. Most of the size comes from the manifests: each tag outline carries a
full copy of its page's transcription (see
[editioncrafter-process-explained.md](editioncrafter-process-explained.md)).

### 3. Broken image data from Corpora (tested)

- **All 55 Met images are placeholders.** Every page of *Deorum dearumque
  capita…* points at `https://collectionapi.metmuseum.org/api/collection/v1/iiif/x/main-image`,
  with a literal `x` where the object number belongs, and returns 404.
  Thumbnails are broken, and opening a page sets off fault 1.
- **27 documents have a page with no image address** (all `f0001`, mostly
  title pages). The viewer leaves those pages out. The sidebar still shows
  them as broken thumbnails, and clicking one does nothing.

### 4. Every thumbnail is distorted (read from the code; image sizes tested)

The TEI gives every page a placeholder size of 1000 × 800. Thumbnails are
requested at exactly that shape (`/full/100,80/…` in the sidebar,
`/full/130,104/…` in the viewer), and image servers stretch to the size
asked for. Real images checked: V&A 1875 × 2500 (portrait), micr.io
3942 × 2412, Corpora 4032 × 3024. So portrait prints come out squashed
sideways, and wide ones squeezed. The zoomable main image is unaffected,
because it reads the real size from `info.json`.

### 5. 452 motif tags are invisible to search (tested)

Tags whose IDs aren't in the motif list are dropped when the database is built,
so filtering by those motifs doesn't find those areas. See
[missing-motifs.md](missing-motifs.md).

### 6. Outside services needed on every visit (read from the code)

If cdnjs is unreachable, the database can't be opened and the Tag Explorer
never loads. If an image host is down, its pages have no images, and opening
one sets off fault 1. Every manifest also hard-codes the production address,
so a copy of the site elsewhere, or a local preview, still loads text from
the live site.

## Smaller problems (read from the code)

| Problem | Effect |
|---|---|
| Filters use AND only | Choosing two designers, or two languages, shows documents that have *both*, usually none. You can't ask for "either". |
| First tag added to the address becomes `null,<tag>` | A stray `null` tag in `?tagsLeft=`. Harmless, but untidy in shared links. |
| Filter groups not sorted | A misplaced `;` in the query means the `ORDER BY` is ignored, so groups appear in database order. |
| Thumbnail fallback is wrong | If a thumbnail fails, the retry URL is built by cutting 9 characters off the image address, which only works for addresses ending in `info.json`, and none do. |
| Two "Printmaker" groups | Corpora has two Printmaker role records. See [editioncrafter-database-explained.md](editioncrafter-database-explained.md). |
| Authors not filterable | Left out on purpose by the database tool. |
| Glossary link in every manifest | Points at another project's sample glossary. The viewer ignores it, because `config.json` sets no glossary. |
| Unused document-filter panel | `DocumentFilters.jsx` queries tables that don't exist (`roles`, `people`, `keywords`…). It's switched off in this version; switching it on would crash the sidebar. |

## What would help most

| Fix | Where | Removes |
|---|---|---|
| Fill in the Met object numbers and the 27 missing images in Corpora, then regenerate | Corpora → `update_tei` → rebuild | Fault 3, and the most likely everyday trigger of fault 1 |
| Run `bin/check_public.py` before every deploy | this repo | The "one missing manifest blanks the site" case of fault 1 |
| Write real image sizes into the TEI (`lrx`/`lry` from each `info.json`) | `src/scripts/tei.mjs` (`getSurfaceData`) | Fault 4 |
| Catch failed requests in the loader; load a document's manifest only when it's opened | EditionCrafter package (upstream) | Faults 1 and 2 |
| Stop copying the page HTML into every tag outline | EditionCrafter CLI (upstream) | Most of the size in fault 2 |
| Bundle sql.js with the site instead of loading it from cdnjs | EditionCrafter package (upstream) | Part of fault 6 |
| Fix the missing motifs | TEI + Corpora | Fault 5 |

The first three can be done in this project. The rest are changes to the
EditionCrafter packages and would go to their maintainers.
