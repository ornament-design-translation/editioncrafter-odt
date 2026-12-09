# Customizing the web app for O:D:T

This repo started as the generic **EditionCrafter Project React Template**.
The pages, navbar and styling are still mostly that template's defaults. This
guide shows where project-specific features can be added and how deep each
kind of change has to go.

It describes **`@cu-mkp/editioncrafter` version `1.3.1-beta.11`**, the version
pinned in `package.json`, read from that version's published source
(December 2026). Other versions differ: for example, `manifestPath` below
exists in beta.11 but not in the `1.3.1` release. Each recipe says whether it
was **tested** or **read from the code**. None has been tested in a browser yet.

For how the viewer loads and where it fails, see
[webapp-explained.md](webapp-explained.md).

<!-- toc -->
## Contents

- [What is generic now](#what-is-generic-now)
- [Where the site lives](#where-the-site-lives)
- [What "build" means in this guide](#what-build-means-in-this-guide)
- [How deep does the change go?](#how-deep-does-the-change-go)
- [Level 1: `data/config.json`](#level-1-dataconfigjson)
- [Level 2: pages, navbar, branding](#level-2-pages-navbar-branding)
  - [Add a page](#add-a-page)
  - [Share one layout (recommended before adding several pages)](#share-one-layout-recommended-before-adding-several-pages)
  - [Branding](#branding)
  - [Content written in Markdown](#content-written-in-markdown)
- [Level 3: CSS](#level-3-css)
- [Level 4: your own React components](#level-4-your-own-react-components)
  - [Use the plain viewer with notes, glossary or a third pane](#use-the-plain-viewer-with-notes-glossary-or-a-third-pane)
  - [Pages that query the database](#pages-that-query-the-database)
  - [The Record List page](#the-record-list-page)
- [Level 5: the data](#level-5-the-data)
- [Level 6: things that need a change to EditionCrafter](#level-6-things-that-need-a-change-to-editioncrafter)
- [Checklist for a new feature](#checklist-for-a-new-feature)

<!-- tocstop -->

## What is generic now

| Part | File | State |
|---|---|---|
| Home page (the viewer) | `src/pages/index.astro` | Template default. Shows Tag Explorer, because `config.json` has `"tagExplorer": "true"` |
| Record list | `src/pages/_records.astro` | Template default, **switched off** because it is empty for O:D:T (see [The Record List page](#the-record-list-page)) |
| About page | `src/pages/about.astro` | **Placeholder "Lorem ipsum" text** |
| Navbar | `src/components/Navbar.astro` | EditionCrafter logo and name, one link (About). The Record List link is commented out |
| Favicon | `public/ec_logo.svg` | EditionCrafter logo |
| Page titles | each page's `<title>` | "EditionCrafter", "About" |
| Colours, fonts, viewer layout | inside the EditionCrafter package | Package defaults (dark red `#792421`, Google Fonts) |

## Where the site lives

Since 8 December 2026 the site is at **https://printexplorer.odtproject.org**,
served from the top of the domain. Old
`ornament-design-translation.github.io/editioncrafter-odt/…` links redirect there.

Three settings must agree with that address. Change all three together if
the site ever moves again:

| Setting | Value now | Under a path (as it was) |
|---|---|---|
| `base` in `astro.config.mjs` | `"/"` | `"/editioncrafter-odt"` |
| `baseURL`, `dbUrl`, `viewerUrl` in `data/config.json` | `""`, `"/odt-dec-2026.sqlite"`, `"/"` | each starting `/editioncrafter-odt` |
| `-u` when generating the document folders | `https://printexplorer.odtproject.org` | `https://ornament-design-translation.github.io/editioncrafter-odt` |

The domain itself is set in the repo's **Settings → Pages**. GitHub stores it
as a `CNAME` file on the `gh-pages` branch, and the deploy keeps it there.
Changing it there commits to `gh-pages` and republishes the site, but
doesn't touch `main`.

## What "build" means in this guide

Three different things get built, by three different commands. They are run
from the top folder of this repo (`editioncrafter-odt/`).

| Build | What it makes | Command | When it's needed |
|---|---|---|---|
| **Site build** | The website itself: Astro turns `src/`, `data/config.json` and everything in `public/` into finished pages in `dist/` | `npm run build` | After any change to `src/`, `data/config.json` or `public/` |
| **Document folders** | One folder per TEI document, `public/<doc>/` (manifest, HTML and XML of the text) | `editioncrafter process -f data/processing_output -o public -u https://printexplorer.odtproject.org` | After the TEI files change |
| **Database** | The single `.sqlite` file in `public/` behind the document list, filters and tag search | `editioncrafter database -f data/processing_output -o public/odt-<month>-<year>.sqlite`, then set `dbUrl` in `data/config.json` to the new file | After the TEI files change |

The site build is the one meant by "rebuild" below unless another is named.

**Site build, in practice:**

- **You don't run it to publish.** Pushing to `main` starts
  `.github/workflows/deploy.yml`, which runs `npm install` and
  `npm run build` on GitHub and publishes `dist/` to GitHub Pages. It takes
  a few minutes; progress is on the repo's *Actions* tab.
- **To check it on your own machine before pushing:**
  ```bash
  npm install                         # once, and after package.json changes
  npm run build && npm run preview
  ```
  then open `http://localhost:4321/`. This serves exactly what GitHub Pages
  will serve.
- **While working, no build is needed.** `npm run dev` serves the site at
  `http://localhost:4321/` and reloads when you save a
  file. If a change to `data/config.json` doesn't show, stop it and start it
  again.

**Document folders and database, in practice:**

- These come from the EditionCrafter command-line tool, a separate program.
  On a Mac, put `npx -y @cu-mkp/editioncrafter-cli@1.3.0-beta.8` in place of
  `editioncrafter` in the commands above.
- **The deploy action does not run them.** It only does the site build, from
  whatever is committed. So after running either one, commit the changed
  files in `public/` (and `data/config.json`), then push.
- The full procedure, with checks, is in [rebuild-mac.md](rebuild-mac.md)
  (steps 3 to 7) and [rebuild-codespaces.md](rebuild-codespaces.md). The
  tools themselves are explained in
  [editioncrafter-process-explained.md](editioncrafter-process-explained.md)
  and [editioncrafter-database-explained.md](editioncrafter-database-explained.md).

## How deep does the change go?

Start at the top and go down only as far as you need to.

| Level | What you change | Example features | What has to be built |
|---|---|---|---|
| 1 | `data/config.json` | Labels, which database, which viewer | Site build |
| 2 | Astro pages and components in `src/` | New pages, navbar, branding, About text | Site build |
| 3 | CSS | Colours, fonts, spacing, how TEI text looks | Site build |
| 4 | Your own React components | Pages that query the database, custom wrappers | `npm install` if you added a library, then site build |
| 5 | The data: TEI, Corpora scripts, database | Filter groups, image metadata, motif lists | Document folders and/or database, commit `public/`, then site build |
| 6 | The EditionCrafter package itself | Viewer behaviour, theme colours, load order | New package version, `npm install`, then site build |

Every change goes live the same way: commit, push to `main`, and the deploy
action does the site build and publishes it (see above).

## Level 1: `data/config.json`

Every page imports this file. Its values are copied into the pages **during
the site build** (`npm run build`), not read when someone visits. A change
reaches the live site only after it is pushed and the deploy action has
rebuilt the site.

| Key | Used by | Effect |
|---|---|---|
| `documentName` | viewer | Title shown in the viewer's navigation bar |
| `transcriptionTypes` | viewer | Names in the text-layer menu. Keys must match the TEI `<text xml:id>`s; values are the labels, so `"translation": "English translation"` is fine |
| `dbUrl` | Tag Explorer, Record List (switched off) | Which `.sqlite` file in `public/` to load, e.g. `"/odt-dec-2026.sqlite"` |
| `baseURL` | Tag Explorer | Where document folders live (`<baseURL>/<local_id>/…`). **`""` for this site**, not `"/"`: the viewer adds the `/` itself, and `"/"` gives `//caryatidum/…`, which browsers read as a site called "caryatidum" |
| `manifestPath` | Tag Explorer | Path of each manifest inside its folder. Default `/iiif/manifest.json` |
| `tagExplorer` | `index.astro` | `"true"` shows Tag Explorer; anything else shows the plain viewer |
| `recordLabel` | Record List (switched off) | Heading of the record list. Default "Records" |
| `viewerUrl` | Record List (switched off) | Where record links point (the viewer page) |

**Trap: `tagExplorer` is the string `"true"`, not the boolean.**
`index.astro` compares it with `=== "true"`, so `true` without quotes
switches Tag Explorer **off**.

**Trap: in Tag Explorer mode most viewer options are ignored.** The viewer
also supports `notesURL` (a Markdown "Notes" layer), `glossaryURL` and
`threePanel` (a third pane). But Tag Explorer passes on only `documentName`,
`transcriptionTypes`, `baseURL` and `manifestPath`; it works out the rest
itself, in the visitor's browser, from the database. Adding `notesURL`, `glossaryURL` or `threePanel` to
`config.json` therefore does nothing while `tagExplorer` is `"true"`.
*(Read from the code: `TagExplore/index.jsx`, `generateECProps`.)* To use
them, see Level 4.

## Level 2: pages, navbar, branding

Astro makes every file in `src/pages/` into a page, so a new page needs no
registration. `src/pages/team.astro` becomes `/team`, and
subfolders become nested URLs. Plain `.md` files there also become pages.
Names starting with `_` are skipped.

To **switch a page off** without deleting it, put `_` in front of its file
name and comment out its link in `Navbar.astro` with `{/* … */}`. Commenting
out the link alone is not enough: the page would still be built at its URL.
The Record List page is switched off this way (see
[The Record List page](#the-record-list-page)).

### Add a page

1. Copy `about.astro` to the new name and change the title and content.
2. Add a link in `src/components/Navbar.astro`. The navbar does not find new
   pages by itself:
   ```astro
   <a href={getUrl('team')}>Team</a>
   ```
3. Use `getUrl('…')` (from `src/util/path.js`) for every link and every file
   in `public/`. It adds the site's base path, `base` in `astro.config.mjs`.
   Since the move to `printexplorer.odtproject.org` the base is `/`, so a bare
   `/team` link would also work today. `getUrl` keeps links working if the
   site ever moves under a path again, as it was at
   `…github.io/editioncrafter-odt/` until December 2026.

### Share one layout (recommended before adding several pages)

Today each page repeats the whole HTML wrapper: favicon, title, navbar,
`body { margin: 0 }`. A layout removes that repetition. Create
`src/layouts/Base.astro`:

```astro
---
import Navbar from "../components/Navbar.astro";
import { getUrl } from "../util/path";
const { title } = Astro.props;
---
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <link rel="icon" type="image/svg+xml" href={getUrl('ec_logo.svg')} />
    <title>{title} · Ornament : Design : Translation</title>
  </head>
  <body>
    <Navbar />
    <slot />
  </body>
</html>
<style is:global>
  body { margin: 0; }
</style>
```

A page then needs only its content:

```astro
---
import Base from "../layouts/Base.astro";
---
<Base title="Team">
  <main class="container">…</main>
</Base>
```

This also fixes two template faults: the pages have no `<head>`, and they
have no `lang` attribute.

### Branding

- **Logo and name in the navbar:** replace `ec_logo.svg` and `ec_name.svg` in
  `public/`, or change the `<img>` tags in `Navbar.astro`.
- **Favicon:** the `<link rel="icon">` on each page, or once in the layout.
- **About page:** replace the placeholder text in `about.astro`. Writing it as
  `src/pages/about.md` is easier for long prose.

### Content written in Markdown

For pages that are mostly text (methods, credits, a motif guide), use `.md`
files in `src/pages/` with a layout named in the front matter:

```md
---
layout: ../layouts/Prose.astro
title: How to use the Tag Explorer
---
# How to use the Tag Explorer
…
```

The layout receives `title` as `Astro.props.frontmatter.title`.

## Level 3: CSS

**Trap: a page's `<style>` block does not reach the viewer.** Astro scopes
`<style>` to the elements written in that file. The viewer, the Tag Explorer
sidebar and the TEI text are drawn later by React, so scoped rules never
match them. Use `<style is:global>`, or a CSS file imported in the layout:

```astro
---
import "../styles/odt.css";
---
```

Useful hooks, each read from the beta.11 source:

| Selector | What it is |
|---|---|
| `.editioncrafter` | The whole viewer |
| `.tag-explore`, `.tag-explore-sidebar` | Tag Explorer and its sidebar |
| `.editioncrafter-record-list` | Record List page (switched off) |
| `.transcriptionViewComponent`, `.transcriptContent` | The text pane |
| `tei-p`, `tei-hi`, `tei-head`, `tei-note`, … | The TEI text. Each TEI element keeps its name with `tei-` in front |
| `tei-hi[rend="italic"]` | TEI attributes are kept too, so you can style by them |
| `.image-metadata` | The image metadata panel (Level 5) |

Example `src/styles/odt.css`:

```css
/* TEI text */
.editioncrafter tei-hi[rend="italic"] { font-style: italic; }
.editioncrafter tei-hi[rend="sup"]    { vertical-align: super; font-size: 0.8em; }

/* Tag Explorer sidebar */
.tag-explore-sidebar { font-family: "Inter", sans-serif; }
```

The package's own TEI styles live in `scss/_CETEIcean.scss` and are nested
under `.editioncrafter`. A rule must be at least as specific as theirs, so
start yours with `.editioncrafter` as well.

**Can't be done with CSS alone:** the main colour (`#792421`) and the
secondary colour are set in a Material UI theme inside the package, and are
used in places CSS can't easily reach. Overriding the visible elements one by
one works but is fragile. A real change belongs at Level 6.

## Level 4: your own React components

React components can't be written inside `.astro` files directly. Put them in
`src/components/*.jsx` and use them from a page with `client:only="react"`.

**Trap: props from `.astro` must be plain data.** Strings, numbers, arrays and
objects work. Functions and components don't survive being handed to a
`client:only` component. If a feature needs a function, write it inside the
`.jsx` file.

### Use the plain viewer with notes, glossary or a third pane

Tag Explorer ignores those options (Level 1). The plain viewer accepts them.
For example, a page for one document with a notes layer:

```astro
---
import EditionCrafter from "@cu-mkp/editioncrafter";
import Base from "../layouts/Base.astro";
import config from "../../data/config.json";
---
<Base title="Caryatidum">
  <EditionCrafter
    client:only="react"
    documentName="Caryatidum"
    transcriptionTypes={config.transcriptionTypes}
    iiifManifest={`${config.baseURL}/caryatidum/iiif/manifest.json`}
    notesURL={`${config.baseURL}/notes/caryatidum.md`}
    threePanel={true}
  />
</Base>
```

*(Props read from the code, `rootReducer.js`. Not tested.)*

### Pages that query the database

The `.sqlite` file in `public/` can be read by any page, which is the most
flexible way to add project-specific views: a motif index, a list of
designers, counts per printmaker. The pattern, from the package's own
`RecordList`:

```jsx
// src/components/MotifIndex.jsx
import { useEffect, useState } from "react";
import initSqlJs from "sql.js";
import sqlJsInfo from "sql.js/package.json";

export default function MotifIndex({ dbUrl }) {
  const [rows, setRows] = useState(null);

  useEffect(() => {
    (async () => {
      const SQL = await initSqlJs({
        locateFile: f => `https://cdnjs.cloudflare.com/ajax/libs/sql.js/${sqlJsInfo.version}/${f}`,
      });
      const buf = await (await fetch(dbUrl)).arrayBuffer();
      const db = new SQL.Database(new Uint8Array(buf));
      const res = db.exec(`
        SELECT tags.name, COUNT(*) AS uses
        FROM tags JOIN taggings ON taggings.tag_id = tags.id
        GROUP BY tags.id ORDER BY tags.name`);
      setRows(res[0]?.values ?? []);
      db.close();
    })();
  }, [dbUrl]);

  if (!rows) return <p>Loading…</p>;
  return <ul>{rows.map(([name, uses]) => <li key={name}>{name} ({uses})</li>)}</ul>;
}
```

Notes:
- `sql.js` must be added to `package.json` (`npm install sql.js`). The
  `locateFile` line loads the matching engine file from cdnjs, the same way
  the package does.
- Table and column names are in
  [editioncrafter-database-explained.md](editioncrafter-database-explained.md).
- A link into the viewer has the form
  `/#/ec/<local_id>_<page>/f/-1/g`; add `?tagsLeft=<xml_id>`
  to preselect a motif.

### The Record List page

**The Record List page is switched off, because for O:D:T it is empty.** When
built, it shows "Records (0)", and both of its sidebar filter lists are empty. *(Read from the code and checked
against `public/odt-dec-2026.sqlite`; not opened in a browser.)*

The reason is that it lists **tagged text**, and O:D:T tags **images**:

- A *record* is a tagged text division (TEI `<div>`) in a transcription or
  translation, listed with the tagged phrases (`<seg>`) inside it. That
  suits an edition whose entries are text, such as the Making and Knowing
  manuscript's recipes.
- O:D:T tags areas of the images (TEI `<zone>`) instead. All 20,399 elements in
  the December 2026 database are zones, and there are no `div` or `seg`
  elements, so the page has nothing to list.

The page and its navbar link came with the template. They were switched off in
December 2026:

- `src/pages/records.astro` was renamed `src/pages/_records.astro`, so the
  site build skips it.
- Its link in `src/components/Navbar.astro` was commented out.

Like any change to `src/`, this reaches the live site only once it is pushed
to `main`. It is now live, so `/records/` gives a "not found" page.

**To bring it back**, if O:D:T ever tags its transcriptions with `<div>` and
`<seg>`: rename the file to `records.astro`, uncomment the link, regenerate the
database, and run the site build (`npm run build`). Also pass `layers` in
`records.astro`. Each record draws a phrase table that starts with `Object.keys(ctx.layers)`, and
without `layers` that would throw as soon as the first record is drawn:

```astro
<RecordList
  client:only="react"
  dbUrl={config.dbUrl}
  recordLabel={config.recordLabel}
  viewerUrl={config.viewerUrl}
  layers={config.transcriptionTypes}
/>
```

`layers` lists the text layers the phrase table can switch between, in the
same form as `transcriptionTypes`.

## Level 5: the data

Several features that look like "app" features are actually driven by data,
so they change without touching `src/`.

| Feature | Comes from | How to change it |
|---|---|---|
| Sidebar filter groups (Designer, Printmaker, …) and their values | `taxonomies` and `tags` tables in the database | Change Corpora, run `update_tei`, then regenerate the database (`editioncrafter database`). See [editioncrafter-database-explained.md](editioncrafter-database-explained.md) |
| Motif names in filters and tags | The TEI header's motif list | `update_motifs` / `update_tei`, then regenerate the document folders and the database. See [update-motifs-explained.md](update-motifs-explained.md) and [missing-motifs.md](missing-motifs.md) |
| Document list and names | `documents` table (`name`, `local_id`) | Regenerate the database (`editioncrafter database`). `local_id` must equal the folder name in `public/` |
| Image metadata panel under each image | Each canvas's `metadata` in the IIIF manifest | `editioncrafter process`. The panel shows each value; a value starting with `http` becomes a link |
| What the TEI text says and its markup | TEI files | FairCopy, then regenerate the document folders (`editioncrafter process`) and the database |
| New fields pulled from Corpora | `src/scripts/tei.mjs`, `bin/*.js` | Change the scripts, run them, then regenerate the document folders and the database. See [generate-tei-explained.md](generate-tei-explained.md) and [update-tei-explained.md](update-tei-explained.md) |

*(Image metadata panel read from the code: `ImageView.js` and
`ImageMetadata.js`. The panel expects `metadata` as a plain object of
labels and values. Whether `editioncrafter process` writes it in that form
has not been checked.)*

## Level 6: things that need a change to EditionCrafter

These are fixed inside the package and can't be changed from this repo:

- The theme colours (`#792421`, `#EBE3DD`) and the Google Fonts it loads
- Viewer layout, buttons, and the help text
- Loading every manifest up front, and the error handling
  ([webapp-explained.md](webapp-explained.md), faults 1 and 2)
- The sql.js copy loaded from cdnjs
- Which config options Tag Explorer passes on to the viewer
- What the sidebar shows for each document

Options, from least to most effort:

1. **Ask upstream.** Open an issue or PR on `cu-mkp/editioncrafter`. Best for
   changes other projects would also want, such as a `theme` prop or passing
   `notesURL` through Tag Explorer.
2. **Patch the installed package.** `patch-package` stores a small diff in
   this repo and reapplies it after every `npm install`. Good for a one-line
   fix while waiting for upstream. The patch has to be redone when the
   version changes.
3. **Fork it.** Publish your own package, or point `package.json` at a Git
   branch. Full control, but you carry every upstream update yourself.

Before upgrading the pinned version, re-check the traps in this guide.
`1.3.1` and `1.3.2` have been released since beta.11.

## Checklist for a new feature

1. Find its level in the table above and start there.
2. If it is a data change, regenerate the document folders and/or the
   database first (see "What "build" means" above).
3. Try it with `npm run dev`. Then do a site build and check that:
   `npm run build && npm run preview`, at
   `http://localhost:4321/`.
4. Commit everything that changed, including `public/` and
   `data/config.json` for data changes, and push to `main`.
5. When the deploy action on the *Actions* tab finishes, check the live
   site.
6. Add the feature to this guide.
