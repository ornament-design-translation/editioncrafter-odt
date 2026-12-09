# A static version of the site: the prototype

The live site depends on one large React component (EditionCrafter's Tag
Explorer). It downloads everything before showing anything, and one failed
request can freeze it until the page is reloaded (see
[webapp-explained.md](webapp-explained.md)). This document describes a
prototype of the alternative: a **fully static** version, made of plain HTML
pages, CSS, SVG and a few lines of JavaScript. Images come straight from the
IIIF image servers.

The prototype covers two documents. Its purpose was to answer one question
before building the rest: **can the tagged areas be drawn correctly over the
images without the viewer?** They can.

Each finding below says whether it was **tested** (built and checked in a
browser or with a script) or **read from the code**. Everything here was
tested in December 2026 unless it says otherwise.

<!-- toc -->
## Contents

- [Where it is](#where-it-is)
- [What it covers](#what-it-covers)
- [How it works](#how-it-works)
  - [The pages](#the-pages)
  - [The images](#the-images)
  - [The tagged areas](#the-tagged-areas)
  - [The data](#the-data)
  - [Files](#files)
- [What the prototype established](#what-the-prototype-established)
  - [The outlines line up (tested)](#the-outlines-line-up-tested)
  - [The image servers can serve it (tested)](#the-image-servers-can-serve-it-tested)
  - [What was fixed along the way (tested)](#what-was-fixed-along-the-way-tested)
  - [Checks run (tested)](#checks-run-tested)
- [What it would fix](#what-it-would-fix)
- [Data problems it shows](#data-problems-it-shows)
- [What a full build still needs](#what-a-full-build-still-needs)

<!-- tocstop -->

## Where it is

| | |
|---|---|
| Branch | `static-prototype`, made from `main` |
| Folder | `~/Github/editioncrafter-odt-static`, a separate git worktree of this repo |
| Commits | `e6aa98e` (prototype), `75cf1c6` (fixes) |
| Pushed? | No. The branch has no upstream, so a plain `git push` can't send it to `main` and deploy it by accident |

**To see it:**

```bash
cd ~/Github/editioncrafter-odt-static
npm install                          # once
npm run build && npm run preview
```

Then open `http://localhost:4321/editioncrafter-odt/browse/`. The prototype
branch was made before the site moved to `printexplorer.odtproject.org`, so it
still uses the old `/editioncrafter-odt` base path; it would need the same
three settings changed as the main site (see "Where the site lives" in
[customizing_guide.md](customizing_guide.md)) before being merged. The existing
pages (`/`, `/about/`, `/records/`) are unchanged on this branch and still
work. The Record List page (`/records/`) has since been switched off in the
main site's code, because it is empty for this project (see
"The Record List page" in [customizing_guide.md](customizing_guide.md)). The
prototype branch was made before that and still builds it.

## What it covers

| Document | Image server | Pages | Tagged areas |
|---|---|---|---|
| *Caryatidum* (`caryatidum`) | TAMU (`iiif.dh.tamu.edu`) | 17 | 1,724 |
| *Grottesco: in diversche manieren* (`grottesco_in_diversche_manieren`) | micr.io (`iiif.micr.io`) | 16 | 2,711 |

They were chosen to cover two image servers, landscape and portrait images,
pages with text, and many tagged areas. Both have plain ASCII folder names.

The build makes **237 static pages** under `/browse/`, alongside the existing
site's 3 (2 once the Record List page is switched off here too):

| Page | Address | Count | Shows |
|---|---|---|---|
| Home | `/browse/` | 1 | Documents, people and places, every motif with its count |
| Document | `/browse/<doc>/` | 2 | Designer, printmaker, publisher, places, languages; page thumbnails; motifs in the document |
| Page | `/browse/<doc>/<page>/` | 33 | The image with every tagged area outlined; the motifs on the page; transcription and translation where they exist |
| Motif | `/browse/motif/<motif>/` | 195 | A cropped image of every area tagged with the motif, grouped by document |
| Person or place | `/browse/by/<designer, printmaker, …>/<name>/` | 6 | The documents with that designer, printmaker, publisher, location or language |

## How it works

### The pages

- **Built by Astro, in this repo.** The pages are ordinary Astro pages under
  `src/pages/browse/`. `npm run build` makes them with the rest of the site,
  so the deploy action would publish them with no changes.
- **No React.** None of the browse pages loads the EditionCrafter package.
  Their CSS is inlined. *(Tested: no React code appears in the built pages.)*
- **One small script.** Each page view has a short inline script that
  highlights a motif's areas and links text to areas. Without JavaScript,
  everything else still works: the image, every area as a link, and the
  text. *(Tested with JavaScript switched off.)*

### The images

Images are requested from the IIIF servers as plain JPEGs, using the
standard IIIF Image API address form. No viewer library is involved:

| Use | Example request |
|---|---|
| Page image | `<image>/full/1600,/0/default.jpg` (never wider than the original) |
| Thumbnail | `<image>/full/!300,300/0/default.jpg` (keeps its real proportions) |
| Motif crop | `<image>/<x>,<y>,<w>,<h>/!240,240/0/default.jpg` |
| Full size | `<image>/full/max/0/default.jpg` (a link under each page image) |

Because thumbnails keep their real proportions, the distorted thumbnails of
the live site (fault 4 in [webapp-explained.md](webapp-explained.md)) don't
happen here.

### The tagged areas

Each tagged area is drawn as an SVG shape laid over the image: a `<rect>`
for rectangles and a `<polygon>` for outlines. Each shape is a link to its
motif's page and has a tooltip naming its motifs.

- **Hover** an area to outline it and see its motif.
- **Show all outlines** (a checkbox) draws every area at once, using CSS only.
- **Choose a motif** in the list beside the image to outline all its areas.
  The address changes to `#m-<motif>`, so the selection can be bookmarked or
  shared, and the crops on motif pages link to pages this way.
- **Hover a text passage** to highlight the area it describes, when the TEI
  links them (`<div facs="#…">`).

### The data

The pages read one data file, `src/data/browse.json`. A script makes it:

```bash
node bin/browse-data.mjs                      # the two prototype documents
node bin/browse-data.mjs caryatidum ...       # other documents
```

It reads:

| Source | For |
|---|---|
| The database named in `data/config.json` | Document names, designer and other people, places, languages, motif names and groups |
| `public/<doc>/iiif/manifest.json` | Pages, image addresses, tagged areas and their motifs |
| `public/<doc>/html/<text>/<page>.html` | Transcription and translation |
| Each image server's `info.json` | The real size of each image |

Image sizes are saved in `src/data/image-sizes.json`, so a rerun only asks
for new images. Both files are committed: **the site build reads only these
files and never goes to the network**, so an image server being down can't
break a deploy.

### Files

| File | What it is |
|---|---|
| `bin/browse-data.mjs` | Makes the data file (run by hand) |
| `src/data/browse.json`, `src/data/image-sizes.json` | The data (committed) |
| `src/util/browse.js` | Shared helpers: links, IIIF addresses, counts |
| `src/layouts/Browse.astro` | Page frame and shared styles |
| `src/pages/browse/` | The five page types |
| `package.json` | Adds `sql.js` 1.13.0, already installed as part of EditionCrafter, to read the database |

About 800 lines in all.

## What the prototype established

### The outlines line up (tested)

**Zone coordinates are in the real image's pixels**, not in the
1000 × 800 placeholder size that every page carries in the TEI and the
manifests. Of the 312 pages in the whole edition that have tagged areas, 310
have areas reaching past 1000 × 800. So each image's real size, from its
`info.json`, is needed to place the outlines. The live viewer gets the same
result by reading `info.json` when a page is opened *(read from the code)*.

Checked for the prototype:

- **Bounds:** all 4,435 areas on the 33 pages fall inside their real image
  size.
- **By eye:** overlays on a landscape page (*Caryatidum* p. 2, 2500 × 1875,
  81 areas) and a portrait page (*Grottesco* p. 2, 4644 × 6148, 198 areas)
  sit exactly on the figures they tag.
- **From the other side:** motif crops cut from the coordinates show the
  right figures (for example, all 7 *gryllus* crops).

Two-thirds of all areas in the edition are polygons (13,662), the rest
rectangles (6,740). Some polygons list their points with commas only
(`x,y,x,y,…`) instead of `x,y x,y …`; the data script reads both. 10 areas
in the edition have `NaN` coordinates and are skipped.

### The image servers can serve it (tested)

| Server | Sized JPEG | Region crop | Full size |
|---|---|---|---|
| TAMU (`iiif.dh.tamu.edu`) | yes | yes | yes (1.2 MB for a 2500 px image) |
| micr.io | yes | yes | yes (4.6 MB for a 4644 px image) |
| V&A | yes | yes | not tried |
| Corpora (`corpora.dh.tamu.edu`) | yes | yes | not tried |
| The Met | no | no | no |

All 55 Met images are broken placeholders (fault 3 in
[webapp-explained.md](webapp-explained.md)).

The heaviest page in the prototype, the *rivet hole* motif page, asks for
628 crops: the first screenful appeared in 0.7 s and all 628 in 6.4 s, with
no failed requests.

### What was fixed along the way (tested)

- **Small areas were unreachable.** SVG draws later shapes on top, so a small
  area drawn before a large one around it couldn't be hovered or clicked: on
  *Caryatidum* p. 2, 70 of 81 areas were covered. Areas are now drawn
  largest first, and every area on the pages checked can be reached.
- **Crops of tiny areas were specks.** A rivet hole is a few dozen pixels
  across. Crops now show at least 240 image pixels around each area, so it
  appears in context.
- **Untagged areas.** 7 areas in these documents carry no motif (one exists
  so a text passage can point at it). They are drawn without a link.

### Checks run (tested)

Driven in Chrome: highlighting from a link and from the list, clearing it,
the show-all checkbox, text-to-area hover, area-to-motif links,
crop-to-page links, images from both servers, the no-JavaScript view, and
the three existing pages (including Record List, since switched off in the
main site's code). All 12,045 internal links on the browse pages
lead to a page that exists.

## What it would fix

Compared with the live viewer (faults from
[webapp-explained.md](webapp-explained.md)):

| Live site | Static version |
|---|---|
| Downloads about 58 MB before showing anything (fault 2) | Each page loads only its own image, text and outlines |
| One failed request freezes the viewer until reload (fault 1) | A failed image affects only that image |
| Needs sql.js from cdnjs on every visit (fault 6) | No database in the browser |
| Thumbnails stretched to 1000 × 800 (fault 4) | Thumbnails in their real proportions |
| 452 tag uses invisible to search (fault 5) | Shown, by their raw ID (see below) |
| Pages live behind `#/` addresses | Every document, page and motif has its own address, so search engines can index it and the Internet Archive can save it |

## Data problems it shows

- **Motifs missing from the motif list.** 24 motif IDs used in these two
  documents aren't in the database's motif list: the same problem as in
  [missing-motifs.md](missing-motifs.md). The static pages still list them,
  in italics, with a note, so these areas can be found.
- **Words run together in the text.** In the *Caryatidum* transcription,
  tagged words follow each other with no space between them, e.g.
  `Veelderleij</foreign></distinct><distinct …><foreign …>dieuerse`. The
  fault is in the TEI itself, so the live viewer shows the same.
- **Text is sparse.** In these two documents, only the title page has a
  transcription and translation. Every other page is image only.

## What a full build still needs

**Work:**

1. Run `bin/browse-data.mjs` for all 152 documents, which fetches about 850
   image sizes once, and repeat the bounds check on every page.
2. Handle folder names with accents, commas or apostrophes in addresses.
   Several documents have them, and accented names can differ in Unicode
   form between the database and the folders (see
   [rebuild-mac.md](rebuild-mac.md)).
3. Decide what to show for the 55 Met images and the 27 pages with no image.
4. Mark the tagged area inside each motif crop. For small areas the crop now
   shows context, but not which detail is the tagged one.
5. Combined filters (motif + designer, the Tag Explorer's main feature) would
   need a small JSON index and a short script. Each single motif, designer or
   place already has its own page.
6. Optional: search, and a sitemap for search engines.

**Decisions:**

- **Link to the images, or copy them?** The prototype links to the IIIF
  servers, as the live site does. Copying them (very roughly 250–400 MB at
  1600 px) would make the site independent of those servers, but needs each
  holder's permission, especially the V&A's. Note that micr.io refused a
  script's default client during testing (it answered `curl` and browsers),
  which matters for bulk copying.
- **Deep zoom?** Plain images can't be zoomed in place. Options: keep the
  full-size link (as now), or add OpenSeadragon, a single self-contained
  script that can be hosted with the site.
- **Beside the viewer, or instead of it?** The prototype lives under
  `/browse/` and leaves the viewer untouched. It could stay as a parallel,
  crawlable version (as the Making and Knowing edition does with its
  `/mirror/`), or become the main site.
