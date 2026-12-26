---
name: weapon-research
description: "Gather references for a weapon before modelling it: a brief from Wikipedia and IMFDB with a source on every number, reference images with author and licence, and an honest list of the views still missing. Use before any weapon blockout, when a gun is named to model, when weapon-authoring asks for references or published dimensions, or when someone mentions IMFDB, reference photos or a modelling brief."
---

# Weapon research

`weapon-authoring` will not start a blockout without references from at least three views
and published dimensions. This skill produces both, and says plainly what is still
missing, so the gap is found before the model rather than in the owner's review.

## Run it

```bash
node skills/weapons/weapon-research/scripts/main.mjs "Heckler & Koch MP5"
node skills/weapons/weapon-research/scripts/main.mjs "M1911" --imfdb "M1911 pistol series"   # pin a title
node skills/weapons/weapon-research/scripts/main.mjs "M4 carbine" --imfdb "M16 rifle series#M4/M4A1 Carbine"   # pin a section
```

A title with `#` (or a redirect to a section) limits both the specification block and the
IMFDB images to that section and its subsections; without one a series page's images come
from its first variants.

Node only, no npm packages. It writes `refs/<slug>/` at the repository root (git-ignored:
reference material, never committed): `brief.md`, `sources.json`, `images/`, and `cache/`,
every raw answer it received, so a re-run asks nobody anything (`--refresh` fetches again).
`--max-wikipedia N` and `--max-imfdb N` (default 10 each) cap the downloads; the rest are
listed as not downloaded. On a series page (M16, AK) the first images are the earliest
variants, so pin the one you build with `#Section`; check the section's own heading first,
as the Mk 18 sits under its own, not under the M4's. An accessory article with no
specification field (STANAG magazine) is refused: its sizes come from callipers or a
model, so ask the owner. Exit 1 means it refused: a missing or empty article, an image
without a machine-readable licence, a robots.txt refusal or a Cloudflare challenge. Report
a refusal; do not work around it, and never fill in a value it did not find.

Both sites are read as wikitext through `?action=raw`: IMFDB's API is switched off, and
Wikipedia's robots.txt disallows `/w/` and `/api/` for unnamed agents. Requests go one at a
time, at least 1.1 s apart per host, under a plain client name (`USER_AGENT` in
`fetcher.mjs`): keep people, accounts and project names out of it. `REPO` in `main.mjs`
resolves four folders up, to this repository's root.

## Read the brief

- **Specification**: one row per field, Wikipedia's infobox beside IMFDB's specification
  bullets, each value tagged [W] or [I] with the article title and revision id stated above
  the table. "absent" means that source has no such field.
- **Comparison** compares the first figure of each source only. `DISAGREE` rows are listed
  again under "Disagreements". Inside the margin (reference-measuring, "Close enough": 25 mm or
  5% for lengths, 5% for weights and other figures) take Wikipedia's figure and note the
  other; beyond it neither value is picked, so ask the owner which wins. A variant's own
  figure is a choice of variant, not a disagreement (the MP5's SD5 790 mm against SD6
  805 mm).
- The first figure is often the base model's, with variants after it ("680 mm; 325 mm
  (MP5K)"). Read the whole cell for the variant you are building.
- When IMFDB redirects to a section of a series page (M1911 to "M1911 pistol series"), the
  table uses that section's block if it has one, else the article's first; "Every IMFDB
  specification block" lists all of them.
- **IMFDB variants** gives each variant's identification notes: they name the details the
  owner checks (trigger groups, stocks, handguards).

## Judge the views

The harness cannot see, so it never claims a view: it reports all six NOT COVERED until
someone has looked. Open every image in `images/` and record what it actually shows in
`refs/<slug>/views.json`, then run it again (the re-run is cached):

```json
{
  "images/wp-01-Heckler-Koch-MP5-1.jpg": { "views": ["right"], "note": "three-quarter, muzzle left" },
  "images/imfdb-02-HK-MP-5-A3.jpg": { "views": ["left"] }
}
```

Views are `left`, `right`, `top`, `underside`, `front`, `rear`; left means the weapon's left
side faces the camera. Count a view only when the image is square enough to trace from: a
three-quarter or in-use photo goes in `note`, not `views`. Never infer a view from a file
name or caption. The brief then states whether both sides and a top or underside exist, and
lists every view not covered: ask the owner for those before the blockout. Measuring the
pictures (scale, outline, `frame.py` numbers) is `reference-measuring`.

## Attribution

- Commons images carry author and licence from the file page's licence markup, in
  `sources.json` with source page, direct URL, caption and UTC retrieval time. Still
  reference only: a CC BY-SA picture does not become a texture or a part of a model.
- IMFDB images are marked "IMFDB media still, fair use - not a shippable asset". Trace from
  them, never texture from them. IMFDB's robots.txt sets `ai-train=no`; nothing fetched
  goes into training.
- Files held only on English Wikipedia (not Commons) are usually non-free; the harness
  lists and skips them.
- Cite the brief by article revision, not by URL alone: both wikis change.
