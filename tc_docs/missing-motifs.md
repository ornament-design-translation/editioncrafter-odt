# Motif tags that the Tag Explorer can't find

Built on 6 December 2026 from `data/processing_output/` (the files the live site
is built from) and Corpora's motif list as it was that day.
Full detail, including every page each tag is on, is in
[`missing-motifs.csv`](missing-motifs.csv).

<!-- toc -->
## Contents

- [The short version](#the-short-version)
- [A. The 61 missing IDs](#a-the-61-missing-ids)
  - [1 · In Corpora now, but missing from the files' motif lists](#1--in-corpora-now-but-missing-from-the-files-motif-lists)
  - [2 · A motif group, which can't be used as a tag](#2--a-motif-group-which-cant-be-used-as-a-tag)
  - [3 · Spelling or word-order variant of an existing motif](#3--spelling-or-word-order-variant-of-an-existing-motif)
  - [4 · Needs an editor's decision](#4--needs-an-editors-decision)
  - [5 · Not a motif](#5--not-a-motif)
- [B. Tags that work today but would break after a refresh](#b-tags-that-work-today-but-would-break-after-a-refresh)
- [Suggested order of work](#suggested-order-of-work)
- [How this was produced](#how-this-was-produced)

<!-- tocstop -->

## The short version

- The TEI files tag image areas with **61 motif IDs that don't appear in any
  file's motif list**. That's **452 tag uses**. The `database` step quietly
  drops them, so searching or filtering by these motifs on the site doesn't
  find those areas.
- **The files' motif lists are out of date.** They have 276 taggable motifs;
  Corpora now has 481 motifs (taggable ones plus groups).
- **Refreshing the lists alone does not solve it, and makes some things worse.**
  `update_motifs` or `update_tei` would fix 16 of the 61 IDs (154 uses). But
  because some motifs were renamed or deleted in Corpora since tagging, it would
  **break 240 tag uses that work today** (section B). The renamed ones and
  the near-misses below can be fixed with a find-and-replace in the TEI. The
  rest need an editor's decision.

| Group | IDs | Uses | What fixes it |
|---|---:|---:|---|
| 1 · In Corpora now, but missing from the files' motif lists | 16 | 154 | Refresh the motif lists |
| 2 · A motif group, which can't be used as a tag | 12 | 131 | Retag with a specific motif, or make groups taggable |
| 3 · Spelling or word-order variant of an existing motif | 23 | 136 | Find-and-replace in the TEI |
| 4 · Needs an editor's decision | 7 | 19 | Editor decides |
| 5 · Not a motif | 3 | 12 | Remove the tag |
| **Total** | **61** | **452** | |

Each tag points at a motif by an ID made from the motif's label in Corpora,
e.g. `ana="#tassel"`. Only bottom-level motifs get IDs. Groups such as
*mask* or *pattern* don't, so they can't be used as tags. See
[update-motifs-explained.md](update-motifs-explained.md).

## A. The 61 missing IDs

### 1 · In Corpora now, but missing from the files' motif lists

These motifs exist in Corpora today as taggable motifs. They were added or rearranged after these files' motif lists were made. Refreshing the lists fixes them, **but see section B before doing so.**

| Tag in the TEI | Uses | Notes | Used in (uses) |
|---|---:|---|---|
| `string` | 55 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > object > fabric > string > string | grottesco_in_diversche_manieren (18), nieuwigheden_van_de_goutsmeeding (8), iacobus_androuetius_du_cerceau_inventor_ante_annos_non_paucos_conscripsit (6), +7 more |
| `hat` | 25 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > object > clothing > hat | caryatidum (12), das_neuw_grottesken_buch_nürnberg_1610 (7), designs_for_box_lids (3), +2 more |
| `military_trophy` | 18 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > object > trophy > military_trophy | military_trophies (14), pendants_and_crosses (2), das_neuw_grottesken_buch_nürnberg_1610 (1), +1 more |
| `fluting` | 8 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > pattern > fluting | passio_verbigenae (7), caryatidum (1) |
| `tool_trophy` | 8 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > object > trophy > tool_trophy | grottesco_in_diversche_manieren (6), das_neuw_grottesken_buch_nürnberg_1610 (2) |
| `unknown_wind_instrument` | 6 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > object > music > wind_instrument > unknown_wind_instrument | military_trophies (6) |
| `nautilus_shell` | 5 | Refresh the motif lists (update_motifs or update_tei). Corpora: organic > animal > part > shell > nautilus_shell | das_neuw_grottesken_buch_nürnberg_1610 (5) |
| `sheep` | 5 | Refresh the motif lists (update_motifs or update_tei). Corpora: organic > animal > mammal > sheep | pendants_and_crosses (5) |
| `unknown_stringed_instrument` | 5 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > object > music > stringed_instrument > unknown_stringed_instrument | designs_for_box_lids (2), military_trophies (2), das_neuw_grottesken_buch_nürnberg_1610 (1) |
| `dog_mask` | 4 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > mask > animal_mask > dog_mask | dieses_buch_mit_40_stücken_eingetheilet (2), military_trophies (2) |
| `pilaster` | 4 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > architectural > columns_and_capitals > pilaster > pilaster | passio_verbigenae (4) |
| `square_column` | 4 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > architectural > columns_and_capitals > square_column > square_column | passio_verbigenae (4) |
| `boar` | 2 | Refresh the motif lists (update_motifs or update_tei). Corpora: organic > animal > mammal > boar | designs_for_box_lids (1), pendants_and_crosses (1) |
| `instrument_trophy` | 2 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > object > trophy > instrument_trophy | designs_for_box_lids (2) |
| `unknown_percussive_instrument` | 2 | Refresh the motif lists (update_motifs or update_tei). Corpora: inorganic > object > music > percussive_instrument > unknown_percussive_instrument | military_trophies (2) |
| `cat` | 1 | Refresh the motif lists (update_motifs or update_tei). Corpora: organic > animal > mammal > cat | einfeltigen_fruchten_und_spitzen_für_die_goldshmidt_und_andere_liebhaber_gemacht_durch_michael_blondinus_fecit (1) |

### 2 · A motif group, which can't be used as a tag

In Corpora these are *groups* (they have motifs beneath them), so they get no ID and can't be matched. Either retag each area with a specific motif from beneath the group, or change the script so groups get IDs too (a change to `src/scripts/tei.mjs`, and a question of what a group tag should mean in the explorer).

| Tag in the TEI | Uses | Notes | Used in (uses) |
|---|---:|---|---|
| `mask` | 76 | Retag with a specific motif under inorganic > mask, or decide that groups should be taggable | caryatidum (64), mansches_de_coutiaus (10), passio_verbigenae (2) |
| `pattern` | 35 | Retag with a specific motif under inorganic > pattern, or decide that groups should be taggable | caryatidum (26), passio_verbigenae (7), mansches_de_coutiaus (2) |
| `skull` | 6 | Retag with a specific motif under organic > animal > skeleton > skull, or decide that groups should be taggable | passio_verbigenae (4), caryatidum (2) |
| `animal` | 3 | Retag with a specific motif under organic > animal, or decide that groups should be taggable | iacobus_androuetius_du_cerceau_inventor_ante_annos_non_paucos_conscripsit (3) |
| `stud` | 3 | Retag with a specific motif under inorganic > architectural > stud, or decide that groups should be taggable | caryatidum (3) |
| `stringed_instrument` | 2 | Retag with a specific motif under inorganic > object > music > stringed_instrument, or decide that groups should be taggable | iacobus_androuetius_du_cerceau_inventor_ante_annos_non_paucos_conscripsit (2) |
| `animal_mask` | 1 | Retag with a specific motif under inorganic > mask > animal_mask, or decide that groups should be taggable | caryatidum (1) |
| `body_armor` | 1 | Retag with a specific motif under inorganic > object > arms_and_armor > body_armor, or decide that groups should be taggable | grottesco_in_diversche_manieren (1) |
| `fabric` | 1 | Retag with a specific motif under inorganic > object > fabric, or decide that groups should be taggable | das_neuw_grottesken_buch_nürnberg_1610 (1) |
| `herm` | 1 | Retag with a specific motif under inorganic > architectural > columns_and_capitals > figural > herm, or decide that groups should be taggable | caryatidum (1) |
| `term` | 1 | Retag with a specific motif under inorganic > architectural > columns_and_capitals > figural > term, or decide that groups should be taggable | caryatidum (1) |
| `wind_instrument` | 1 | Retag with a specific motif under inorganic > object > music > wind_instrument, or decide that groups should be taggable | das_neuw_grottesken_buch_nürnberg_1610 (1) |

### 3 · Spelling or word-order variant of an existing motif

Almost certainly the motif in the *Suggested* column, spelled differently (plural, word order, typo). These can be fixed with a find-and-replace in the TEI. *Medium* means likely but worth a glance.

| Tag in the TEI | Uses | Suggested | Confidence | Used in (uses) |
|---|---:|---|---|---|
| `stud_round` | 97 | `round_stud` | high | passio_verbigenae (97) |
| `hooves` | 5 | `hoof` | medium | caryatidum (3), passio_verbigenae (2) |
| `string_beads` | 5 | `string_of_beads` | high | caryatidum (3), passio_verbigenae (2) |
| `military` | 3 | `military_trophy` | medium | grottesco_in_diversche_manieren (3) |
| `trophy_tool` | 3 | `tool_trophy` | high | passio_verbigenae (3) |
| `column_square` | 2 | `square_column` | high | passio_verbigenae (2) |
| `monster_basilisk` | 2 | `basilisk` | high | passio_verbigenae (2) |
| `monster_sea_swine` | 2 | `sea_swine` | high | passio_verbigenae (2) |
| `putti` | 2 | `putto` | high | caryatidum (2) |
| `tassle` | 2 | `tassel` | high | caryatidum (2) |
| `banner_horizontal` | 1 | `horizontal_banner` | high | passio_verbigenae (1) |
| `mask_human` | 1 | `human_mask` | high | passio_verbigenae (1) |
| `monster_hellmouth` | 1 | `hellmouth` | high | passio_verbigenae (1) |
| `palm_fronds` | 1 | `palm_frond` | high | passio_verbigenae (1) |
| `putti_herm` | 1 | `putto_herm` | high | caryatidum (1) |
| `putti_term` | 1 | `putto_term` | high | caryatidum (1) |
| `rivet_holes` | 1 | `rivet_hole` | high | caryatidum (1) |
| `strippling` | 1 | `stippling` | high | grottesco_in_diversche_manieren (1) |
| `swords` | 1 | `sword` | high | passio_verbigenae (1) |
| `term_male` | 1 | `male_term` | high | passio_verbigenae (1) |
| `trophy_tools` | 1 | `tool_trophy` | high | passio_verbigenae (1) |
| `unknown` | 1 | `unknown_motif` | medium | dieses_buch_mit_40_stücken_eingetheilet (1) |
| `unknown_hybrid` | 1 | `hybrid_unknown` | high | mansches_de_coutiaus (1) |

### 4 · Needs an editor's decision

No clear match. An editor should pick an existing motif or ask for a new one in Corpora.

| Tag in the TEI | Uses | Notes | Used in (uses) |
|---|---:|---|---|
| `circle_stud` | 10 | round_stud? or a new motif | caryatidum (10) |
| `ram_skull` | 4 | animal_skull? (there is a ram_mask, but no ram_skull) | iacobus_androuetius_du_cerceau_inventor_ante_annos_non_paucos_conscripsit (4) |
| `human_head` | 1 | human_mask? or a new motif | grottesco_in_diversche_manieren (1) |
| `satyr_atlantid` | 1 | atlantid? (there is satyr_term, satyr_column, but no satyr_atlantid) | caryatidum (1) |
| `swag_fabric` | 1 | swag? (one entry, alongside swag_of_fabric) | passio_verbigenae (1) |
| `swag_of_fabric` | 1 | swag? (one entry, alongside swag_fabric) | passio_verbigenae (1) |
| `trophy_armor` | 1 | military_trophy? or armor? | passio_verbigenae (1) |

### 5 · Not a motif

Not motif IDs at all. They look like slips when tagging.

| Tag in the TEI | Uses | Notes | Used in (uses) |
|---|---:|---|---|
| `motifs` | 10 | This is the name of the motif list itself, not a motif. Probably a slip when tagging. | varii_generis_partitionum (4), hic_liber_avrifecibvs_valde_vtilis (3), vlakdecoratie_en_grafmonumenten (3) |
| `Ad_spectatorem` | 1 | Looks like a title or inscription pasted into the tag field. | passio_verbigenae (1) |
| `Passio_verbigenae_quae...` | 1 | Looks like a title or inscription pasted into the tag field. | passio_verbigenae (1) |

## B. Tags that work today but would break after a refresh

These IDs are in the files' current motif lists, but Corpora has since renamed
or removed the motif, or turned it into a group. After `update_motifs` or
`update_tei`, tags using them would join the "not found" list unless the TEI
is updated at the same time.

| Tag in the TEI today | Uses | What happened in Corpora | Fix |
|---|---:|---|---|
| `horn` | 78 | renamed to animal_horn | Find-and-replace `#horn` → `#animal_horn` |
| `putto_head` | 56 | no longer in Corpora (deleted or replaced) | Editor decides: pick a replacement, or ask for it back in Corpora |
| `garland` | 22 | renamed to wreath | Find-and-replace `#garland` → `#wreath` |
| `instrument_unknown` | 22 | no longer in Corpora (deleted or replaced) | Editor decides: pick a replacement, or ask for it back in Corpora |
| `fluted` | 20 | renamed to fluting | Find-and-replace `#fluted` → `#fluting` |
| `fruit_vegetable` | 17 | renamed to fruit_vegetable_trophy | Find-and-replace `#fruit_vegetable` → `#fruit_vegetable_trophy` |
| `tool` | 11 | renamed to tool_trophy | Find-and-replace `#tool` → `#tool_trophy` |
| `stringed` | 6 | now a group | Retag with a motif under *stringed_instrument* |
| `merperson` | 3 | no longer in Corpora (deleted or replaced) | Editor decides: pick a replacement, or ask for it back in Corpora |
| `ponyo` | 3 | no longer in Corpora (deleted or replaced) | Editor decides: pick a replacement, or ask for it back in Corpora |
| `putto_full_body` | 2 | now a group | Retag with a motif under *putto* |
| `angel_01` | 0 | no longer in Corpora (deleted or replaced) | Not used, nothing to do |
| `horn_01` | 0 | now a group | Not used, nothing to do |
| `atlantid_01` | 0 | no longer in Corpora (deleted or replaced) | Not used, nothing to do |
| **Total** | **240** | | |

These also changed in Corpora but are **unaffected**: each became a group,
and Corpora added a taggable motif of the same name beneath it, so existing
tags still match: `fruit`, `putto`, `column`, `arch`, `bird_mask`, `griffin`, `lion`, `shell`, `eagle`, `pediment`, `ox_mask`.

## Suggested order of work

1. **Section A, group 3, and the renames in section B:** find-and-replace in
   the tagged TEI (in `data/for_processing/`, or in FairCopy). These are
   mechanical, but **replace whole tags only**: a plain replace of `#tool`
   would also change `#tool_trophy`. Tags are separated by spaces inside
   `ana="…"`, so match the tag followed by a space or a closing quote.
2. **Groups 2, 4 and 5, and the deleted motifs in section B:** an editor's pass.
3. **Then refresh the motif lists** (`update_tei` or `update_motifs`). That
   fixes group 1 and brings the lists in line with Corpora.
4. **Rebuild** ([Codespaces](rebuild-codespaces.md), [Mac](rebuild-mac.md))
   and check that the `database` output has no `Tag #… not found` lines.

## How this was produced

- **Tags used:** every `ana` on a `<zone>` in `data/processing_output/*.xml`
  (the same files the live database was built from; a rebuild reproduced
  the live database exactly).
- **Missing:** not a motif ID in any of those files' motif lists. Also
  checked: none appear in the older snapshots in `data/tei/`, `data/feb13a/`
  or `data/feb20a/`.
- **Corpora:** the public motif list at
  `https://corpora.dh.tamu.edu/api/corpus/6285564874d5f7a229b60520/Motif`,
  read on 6 December 2026. IDs a refresh would produce were worked out with
  the same rules as `src/scripts/tei.mjs`.
- **Suggestions in group 3** come from matching spelling and word order
  against Corpora's taggable motifs. Every suggested motif was checked to
  exist in Corpora as a single, taggable motif.
