# EditionCrafter O:D:T Project

This repo is based on the "EditionCrafter Project React Template" and works the same way except we have added a couple of O:D:T specific scripts for integration with Corpora. These scripts are described below and then the original README follows after that.

## The live site

The site is published at **https://printexplorer.odtproject.org**. Every push to `main` rebuilds it and publishes it with GitHub Pages (`.github/workflows/deploy.yml`). Until 8 December 2026 it was at `https://ornament-design-translation.github.io/editioncrafter-odt/`, and old links there redirect to the new address.

The site is served from the top of the domain, so these settings must stay as they are:

| Setting | Value |
|---|---|
| `base` in `astro.config.mjs` | `"/"` |
| `baseURL` in `data/config.json` | `""` (not `"/"`) |
| `dbUrl` in `data/config.json` | `"/odt-dec-2026.sqlite"`, or whichever database is current |
| `-u` when generating the document folders | `https://printexplorer.odtproject.org`, with no trailing `/` |

To regenerate the document folders:

```bash
editioncrafter process -f data/processing_output -o public -u https://printexplorer.odtproject.org
```

Use version `1.3.0-beta.8` of the EditionCrafter CLI, which the Codespace installs. The `npm install -g @cu-mkp/editioncrafter-cli` command in the template's instructions below installs `1.3.0`, whose databases break the site. On a Mac, use `npx -y @cu-mkp/editioncrafter-cli@1.3.0-beta.8` in place of `editioncrafter`.

The custom domain is set in the repo's **Settings → Pages**.

Step-by-step guides to rebuilding, checking and customizing the site are in [`tc_docs/`](tc_docs/), starting with [rebuild-codespaces](tc_docs/rebuild-codespaces.md) or [rebuild-mac](tc_docs/rebuild-mac.md). Each guide also has a PDF version.

## O:D:T Scripts

The following scripts are included to pull in data from the O:D:T Corpora database as needed.

Notes:

- npm link command
- how to run the database command

### `update_motifs`

Running `update_motifs` will update the TEI header of any XML files in the `data/for_processing` folder to include the most recent motifs list from Corpora. The processed files will be written to `data/processing_output` and can be downloaded and re-imported to FairCopy from there.

### `update_tei`

Running `update_tei` will update the TEI header of any XML files in the `data/for_processing` folder with the most recent data from Corpora, including motifs as well as information on holding and other metadata. Any series in Corpora that do not already have a TEI document in `data/for_processing` will have a fresh one generated. The processed files will be written to `data/processing_output` and can be downloaded and re-imported to FairCopy from there.

### `generate_tei`

Running `generate_tei` will pull all the most recent data from Corpora and generate fresh (un-annotated) TEI files in `data/processing_output` corresponding to any files in `data/processing_input`. To generate fresh TEI files for all series in Corpora, run `generate_tei --mode all`. To generate a fresh TEI file only for one specified series, run `generate_tei -s "<series title>"`.

# EditionCrafter Project React Template

> The template's setup steps below (`BASE_DIR`, `npm run start`) describe a fresh project. This repo is already set up for O:D:T as described above.

[![DOI](https://zenodo.org/badge/883392542.svg)](https://doi.org/10.5281/zenodo.16755979)

This repository provides a starting point for creating an [Astro](https://astro.build/) website using EditionCrafter. It comes with a number of pre-configured examples and step-by-step instructions for configuring your own edition. If you are familiar with web software development, follow the installation instructions to set up your development environment. If you want to get started without setting up a local development environment, this repo is configured to work with GitHub CodeSpaces. The code space comes with the latest EditionCrafter Command Line Interface (CLI) and other dependencies pre-installed. Simply fork this repo and then click on the CodeSpaces button.

## Installation

This is a Javascript based project and you will need Node.js v18 or higher to run it locally. First, clone this repository and then run:

`npm install`

Then, install the EditionCrafter CLI:

`npm install -g @cu-mkp/editioncrafter-cli`

Next, follow the initial setup instructions below.

## Initial Setup

To setup setup your project:

1. Edit the `astro.config` file, replacing BASE_DIR with your project base directory. For local installation, this is "."

2. Edit the `data/config.json` file. Fill in the DOCUMENT_NAME, BASE_DIR, and DOCUMENT_ID. You may also need to adjust the `transcriptionTypes` depending on your document. For more information, please see the ["Getting Started"](https://editioncrafter.org/getting-started/) section of the EditionCrafter website.

## Exploring the Example Documents

This project comes with a number of pre-built example documents for you to try out. Simply replace `data/config.json` with one of these alternative config files:

- fr640-config.json : Demonstrates the use of the EditionCrafter component using the folio 3r from [Secrets of Craft and Nature](https://edition640.makingandknowing.org/#/folios/3r)
- fr640-entries.json : Demonstrates the use of the EntryList component in tandem with the EditionCrafter component.
- cary-config.json : This demonstrates the use of zones in the surface images.

## Getting Started with EditionCrafter CLI

To learn how to use the EditionCrafter CLI to create your own project, please see the ["Getting Started"](https://editioncrafter.org/getting-started/) section of the EditionCrafter website. Note that the props passed into the components are configurable via the `data/config.json` file.

## Running this Project Locally

To run locally, set the BASE_DIR in the steps above to "."

Then use the following command:

`npm run start`

## Upgrading EditionCrafter

This repository contains the latest version of EditionCrafter. To upgrade to a newer version in the future, run the following command:

`npm install @cu-mkp/editioncrafter@latest`

Then, upgrade the EditionCrafter CLI using this command:

`npm install @cu-mkp/editioncrafter-cli@latest`

## Credits

Developed by the [Making and Knowing Project](https://www.makingandknowing.org/) at the Center for Science and Society at Columbia University and [Performant Software Solutions LLC](https://www.performantsoftware.com). Funded by Grant SES-2218218 from the National Science Foundation.
