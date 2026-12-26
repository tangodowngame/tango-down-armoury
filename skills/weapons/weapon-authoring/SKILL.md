---
name: weapon-authoring
description: Build or rework a weapon model in Blender by Python code in this repository, from references to a baked master. Use when modelling a gun from scratch, adding a variant or an option part (stock, magazine, sight, suppressor, handguard), changing a weapon's textures, or fitting geometry from a free model.
---

# Weapon authoring

The MP5A4 is the worked example: `weapons/smgs/hk_mp5/build.py` and its package
`weapons/smgs/hk_mp5/mp5/`, on the shared kit `lib/weapon_kit/` (`frame`, `mesh`, `scene`,
`shading`, `uv`, `texsets`, `bake`, `decal`, `markings`, `union`, `review`, `studio`,
`live`, `build`). A new gun builds on the kit with its own frame, part modules, texture
sets, finish extras and sockets, and copies nothing from `mp5/`; a finish or helper the kit
lacks is added to the kit. Read `weapon-research` first for the references.

## Before the blockout

1. The owner's answers: base model, variants, what is model only.
2. **References from at least three views**: both sides, top or underside, and a reference
   model if the owner has one (see "Reference models" below). One side view is not enough:
   on the MP5 every defect the owner found was in what the side picture could not show.
   Public-domain sources show long guns from the right far more than any other side; on the
   M4 nothing free gave a top, underside or rear. Ask the owner for the missing views as
   soon as research names them: his left side was a Tokyo Marui product shot, good for
   outline and where parts sit, not for depths.
3. Published dimensions, and the reference scaled to the overall length and checked at more
   landmarks (`reference-measuring`, which also holds the owner's close-enough ruling). No
   research source gives a magazine's body dimensions; callipers or a model do. What no
   picture settles goes in the gun's `inferred.py` with its source and confidence
   (`weapons/rifles/ak_family/akm/inferred.py`).
4. Budgets: triangles (up to 25k with the magazine, ruled 3 December 2026; each accessory
   under 3k; the MP5A4 is 17,850, the M4A1 with its STANAG 19,963), 2K texture sets, and
   **draw calls**: the gun must be able to go out as one mesh per texture set plus its
   moving parts, never one mesh per modelled piece (the M4 master holds 28 objects), so
   keep the sets few. A figure on a 4K screen costs draw calls, not triangles; spend
   triangles where a first-person eye lands. Textures cost file size too: the game exports
   at 1K and the M4A1's images were most of its file.

## Build as code

- A new gun gets its own folder in its class, `weapons/<class>/<gun>/`, holding `build.py`,
  its package (`<gun>/`, a module per part), `textures/` and `screenshot.png`, and a line in
  `tools/build_all.sh`. A `pictures_<gun>.json` there lists its options, moving parts and
  close-ups for `tools/proof.py`, which takes the review pictures. The build writes `out/masters/<gun>_master.blend`, headless:
  `blender -b --factory-startup --python weapons/smgs/hk_mp5/build.py -- --bake --out out/masters/mp5_master.blend`.
  Run the whole build again each pass.
- Master frame: real metres, muzzle -Y, top +Z, the left side +X, origin on the trigger
  hand's grip point. `weapon_kit.frame.Frame` maps a side picture's pixels into it
  (`RightFrame` for a right-side picture, `weapons/marksman/hk_psg1/psg1/frame.py`). One
  collection per option (`Stock_Slide`, `Mag_CMag`, `Sight_Dot`, ...), moving parts as
  their own objects with their origins on their pivots.
- Write the master with `--bake` only: UV packing varies from run to run, so only a baking
  build's UVs match its images in `textures/`.
- What failed the QA on the PSG1 blockout (`weapons/marksman/hk_psg1/psg1/`), each fixed in
  the part, not accepted: an outline filleted before `mesh.slab` folds its flat caps over
  themselves when slab offsets it (give slab `(y, z, radius)` points instead); a Bevel limit
  of 30 degrees collapses the steps slab and `rounded_rect` already rounded (most parts bevel
  at 50); a cutter's Boolean removes everything of its own mesh inside it (a screw in a slot
  goes on another object); a detail standing 1 mm or less off the wall it sits on counts as
  z-fighting. Asset QA takes `--no-uv` until the texturing pass makes UVs.
- Two parts that end on the same plane fail as well: set one back 1.5 mm.
- Keep any neck more than twice as thick as its bevel. Bevels that meet in the middle leave
  edges of no length, which only a baking build clears away, so the master and a plain build
  stop matching (the M24's scope base: a 0.5 mm neck under a 0.3 mm bevel). A bevel beside a
  tiny sliver can also collapse to nothing across the whole object: remove the sliver
  (`lib/weapon_kit/slivers.py`) or raise the part's `merge=`.
- On a shared part, set `use_self = False` on a Boolean cut. With self-intersection on, the
  faces can come back in a different order from run to run, and saved UVs follow face order,
  so a gun sometimes stops with "is not the baked one".
- Reading a picture's numbers (grids, profiles, colour edges) is `reference-measuring`.

## Use what is there

Look here before drawing a part, and add a part another gun could use here, in a file of its
own, not in the gun's package.

| For | Where | A gun that uses it |
|---|---|---|
| The command line, texturing and preview of a new gun | `lib/weapon_kit/gun.py`, `build.py` | `weapons/rifles/hk_33` |
| Pistol magazine, sights, controls, grip panels, chequering | `lib/weapon_kit/pistol` | `weapons/pistols/beretta_92fs` |
| Revolver cylinder and crane | `lib/weapon_kit/revolver` | `weapons/pistols/colt_python` |
| AK receiver, controls, furniture, folding stock, black grip | `lib/weapon_kit/ak` | `weapons/rifles/ak_47`, `ak_103`, `weapons/lmgs/rpk` |
| HK roller-delayed rifles | `lib/weapon_kit/hk_rifle` | `weapons/rifles/hk_g3`, `weapons/lmgs/hk21` |
| Belts and feeds | `lib/weapon_kit/belt_fed` | `weapons/lmgs/m249_saw`, `pkm` |
| Pump and semi-automatic shotguns | `lib/weapon_kit/shotgun` | `weapons/shotguns/benelli_m4` |
| AS Val and VSS | `lib/weapon_kit/val` | `weapons/marksman/vss_vintorez` |
| Glued laminate, and thin edge wear | `lib/weapon_kit/laminate.py`, `wear.py` | `weapons/marksman/dragunov_svd`, `weapons/smgs/mac_10` |
| Small shape helpers | `lib/weapon_kit/shapes.py` | |
| Magazines and their cartridges | `weapons/magazines/magazines` | |
| Suppressors, red dot, scopes, foregrip, M203 | `weapons/attachments/attachments` | |

`DayScope` and the scopes built on it (3-9x40, fixed 10x) take their sizes as arguments; a new
size needs a texture set of its own.

## Reference models

Never import or load another model in a build, and never commit an original model file.
A model is either studied and measured, or fitted once and the result stored as Python data:
`../../../weapons/rifles/m16_family`, `weapons/rifles/ak_family/akm/fitted_parts.py`
and `weapons/magazines/magazines/stanag30_mesh.py` are the examples, and
`weapons/rifles/ak_family/akm/studied.py` holds sections measured off a model as numbers.
Keep the model and the one-off fitting script under git-ignored `refs/<slug>/` or `out/`.
Licences: CC0 may be fitted (the owner ruled so for a CC0 Sketchfab M4A1 on 3 December
2026); CC BY may be downloaded and studied ("we are not stealing them we are just studying
them"), its author, page and licence in the research summary, nothing of its mesh or
textures in a master; NC or NoAI models are left alone.

Fitting a CC0 model (the M4):

- Fit it into the master frame with one uniform scale from two landmarks, and report the
  residual at three more (the M4's `FIT_REPORT` heads its `fitted_parts.py`).
- Cut it at the master's seams into its modules and moving parts. Its fused pieces bisect
  cleanly at the upper and lower split and at the grip.
- Keep the published figure wherever the model disagrees by more than 3 mm (scale that
  part locally).
- Moving parts' pivots come from the model's geometry, not the blockout's guesses.

A model of a sister gun covers the parts they share. The owner's G3 (no licence, so studied
only) was fitted into the PSG1's frame with one uniform scale, both guns' sections drawn at
the same stations and their silhouettes from five sides. What it took:

- A game model is rarely to scale: check it as `reference-measuring` checks a picture.
- Its props are not measurements: its cartridges were 7% large, and its magazine was too
  thin to hold the rounds. Take what the guns share and the physics allows.
- Its shells are open, so a cut does not fill: draw sections as outlines.
- Write the measured section into the gun's package as numbers; a build never reads the
  model.
- It is not evenly off: Dmitry's CC0 AKM is wider than our inference at the receiver and
  narrower at the stock and grip, so take each width from its own section. Where a section
  contradicts the side picture (its top cover's dome under the port and ribs), list it for
  the owner rather than build it.

## Judge it

- The silhouette overlay is necessary, not sufficient: see `reference-measuring`.
- **Measure claims, do not read them.** A part said to be turned is checked by face area
  per normal axis, dimensions, or a rendered view.
- Colour from a photo: sample flats, divide out the cast the black parts show.
- Render the same cameras every pass (`side`, `front`, `rear`, `under`, `iso`, and joins
  and sections of their own), so the passes line up. `--live NN-part` (the Glock, the PSG1)
  writes a pass's renders to `out/<weapon>/iter-NN-part/` and the preview to
  `out/<weapon>/live/master_preview.blend`.
- Lighting a review still: the Standard view transform and modest area lights (40, 15,
  25 W), or the dry-film finishes wash out; aim cameras with `to_track_quat("-Z", "Y")`;
  give a three-quarter ortho camera about 1.2 times the bounding diagonal or it crops.
- **The preview hides nothing.** Options that share a place (three magazines in one well,
  the A2 hider under a can) cannot all be fitted, so one is fitted and the rest are laid
  out in a spare row 0.30 m below the gun, beside where they fit; a part with no spare
  position stops the preview build (`preview_layout` in `../../../weapons/rifles/m16_family`).
  The owner looked for the STANAG for a pass because its collection was hidden and the
  C-Mag filled the well. When a part cannot be seen, check the collection's
  `hide_viewport`, not only the object's.

## Saying what shape you want

State geometry in the master frame's axes with a test that settles it: "the drums' axes
along Y; face area dominated by Y normals; from +Y two circles side by side". Not "turn the
drums round". Check placement words against the mechanism (a channel the stock's struts
ride in sits at the same height on both sides).

## What the owner corrected (expect the same on every gun)

- Read the mechanism, not the silhouette: a pin holds the part it pins (the MP5 stock's pin
  is on the stock, not the housing).
- Furniture is curved where a body meets it: a butt hollows to the shoulder (about 9 mm in
  side view, 4 mm across), a foregrip is round and soft, never a box. Stocks and end caps
  run thinner and more tapered than a first pass.
- A stock's top and edges are rounded in section, measured from a reference's sections (a
  model's, cut at several stations), never a box with bevelled corners; he has raised it on
  every gun since the MP5 (the AKM's comb reaches half its width 4 mm below the top).
- A barrel and any muzzle device have a bore visible from the muzzle, never a solid rod (the
  AKM's 7.62 mm, 60 mm deep, through the brake's own larger bore).
- Barrels, gas tubes and blocks are round and chamfered, never blocky: enough sides that no
  facet reads at first person, and a block measured in section (the AKM's gas block is a
  collar and a chamber joined by a web, not a box).
- An accessory housing is local (a light forend's housing over its front third only, eased
  on with a smoothstep), not a deeper whole part.
- Options are not exclusive unless he says so: every pair of options must fit together.
  Prove clearance with a world-space BVH overlap of the evaluated meshes and the nearest
  distance, not by eye (the torch under the can: 0.7 mm; `../../../weapons/rifles/m16_family`,
  run by the M4's `--clearance`).
- Variants differ in the details he knows: trigger group pictograms per model (PDW safe,
  semi, full), the real stock per variant (the PDW's triangular folder), and HK's naming
  (an SD6 with a fixed stock is an SD5).
- Grips are raked and shaped, with a waist and a swelling foot: trace the grip from the side
  photo, never leave an upright block.
- Shapes that identify a gun (a trigger guard, a grip's outline, a trigger's tip) are fitted
  curves with enough points. They are seen against the light, so look at `right.jpg` full size
  for straight segments. Grooves end square: a small end slope catches the light as a dot.
- An option shows what holds it. Look at every state for a sight, scope or launcher standing on
  nothing, and at the well from below for a magazine hanging in an open box.
- Widths come from a front, rear or top picture. A side picture says nothing about them, so list
  every guessed width in the report.
- Published figures can contradict each other (SD5 790 against SD6 805 on one tube): say
  which one wins and ask.
- A control is a shaped part, never a straight bar: the AK's selector is a stamped plate
  with a pressed rib, a ramp up to the plate that closes the charging slot, a lipped front
  end and a chequered finger tab bent out to catch a finger (5 December 2026, from his
  photos of the loose lever). Look for the control in a CC0 model first; Dmitry's had all
  but the tab.
- A CC0 model's paint projected onto our UVs was "much better" than our procedural bake (the
  AK, 5 December 2026): mask the source's background, its rivet and pin rings where ours
  differ, and its stamps; one steel finish per gun. Our geometry stays where the model
  differs (the rivets were not moved), and a factory drawing that contradicts the photos
  and models is ignored. The projection needs the model's own maps, so it cannot be part of
  a build here: its result is kept as the gun's baked textures and the build loads them
  (`tools/build_all.sh` runs the AK family with `--texture`, not `--bake`).

## Materials

Separate finishes from the first pass, each with a roughness range and a micro-surface
(lacquer 0.45 to 0.6 orange peel, polymer 0.65 to 0.8 stipple, semi-gloss magazine,
parkerised barrel); `lib/weapon_kit/shading.py` holds them. Wear sits on edges and where hands
and moving parts rub: pale clouds in the middle of a flat side look like mould. On blued and
phosphate steel it is a thin even line, so use `lib/weapon_kit/wear.py` (0.55 mm reach); the
older mask in `shading.py` reaches 2 to 2.5 mm and floods narrow places such as serrations.

What came out wrong most often on the guns of December 2026, measured against the photos:

- **Blued steel is near black, not navy.** On a proof its flats measure about 25 to 32 out of
  255 with blue a few points above red; the blue shows only in glints. Bare phosphate steel
  (barrels, flash hiders, bolts) is near black too, not pale grey-green.
- **Varnished wood** turns into glossy orange if left alone: keep it brown and dull (roughness
  0.5 to 0.6) with fine grain. Soviet laminate is a dull reddish brown.
- **Smoked and clear magazines** are dark and about 80% opaque, with the rounds as dim shapes.
  Bright rounds pull the eye off the gun.
- **Brass** drawn too yellow looks like plastic: use the material the 5.56 and 7.62 rounds use.
- Compare a small patch of the proof with the same patch of the photo before changing a
  colour. Proofs stand on grey and photos on white, which fools the eye.

What the owner corrected on the M4 (3 December 2026):

- **Markings are engraved, not painted**: a dark recess with a lit lower lip, at the photo's
  size. Near-white fill read as stickers. Selector marks may keep a faint worn fill at most.
  A logo needs a real silhouette (the rampant colt was a blob until redrawn). At 1K a 15 to
  20 px mark is a shape, not letters; the sets are 2K.
- **Judge a finish beside its neighbour, in material preview and a studio render**, not by
  base-colour values: the STANAG passed by numbers and rendered almost white next to the
  receivers. An issue aluminium magazine is dark dry-film near the receivers' darkness, bare
  only at the lips, floor plate edges and the corners that ride the well.
- **A magazine reads loaded**: the top round under the lips and the next round's top beside
  it, the follower down at the floor plate (empty and loaded offsets recorded on it), a
  windowed body full to the lips. One shared round mesh, brass case and copper bullet; only
  what shows from outside is modelled.
- **A magazine is its own model**: it keeps its own frame, texture set and bake. Only
  `weapons/magazines/build.py -- SET` bakes the shared magazines' sets (and writes each one's
  UV layout beside it in `weapons/magazines/textures/`); a gun loads them and stops if one
  is missing, never baking them. Prove a gun's bake leaves them alone: bake the gun, then
  `git status weapons/magazines/textures` and compare checksums.

## Textures and QA

- Sets are 2K: `<set>_bc.png`, `_orm.png` (occlusion, roughness, metallic) and `_n.png`, in
  the gun's `textures/` (Git LFS). Texturing returns each set's texel density (`px_per_m`;
  the MP5's build prints it).
- A shared bake writes over tracked textures, so `weapons/magazines/build.py` and
  `weapons/attachments/build.py` want the sets by name (`--all` for every one). Run
  `git status` straight afterwards. A gun's own `--bake` writes over its textures too.
- UV packing follows the order of collections, so moving a part to another collection means
  baking that gun again.
- A mark or edge wear in the wrong place can be a texture lying over itself: `apart=True` in
  `weapon_kit.build.texture` splits the islands (made for the M1911A1; off by default).
- A new variant's parts get **their own texture sets**: packed into the shared sets they
  diluted every variant's texel density by 30%. Measure px/m before and after.
- Resample textures from float, not from an 8-bit buffer converted to linear (pink and
  green blotches).
- QA with `skills/qa/blender-asset-qa`, `--objects` naming every visible mesh: with anything
  selected it checks only the selection.
- The QA reads two faces facing the same way less than 1 mm apart as z-fighting, so any
  relief under a millimetre (a grip's star, a safety's boss) stacked over the face beneath
  fails it: join it with an exact Boolean union (`lib/weapon_kit/union.py`, used by
  `weapons/pistols/makarov_pm/makarov/union.py`), and keep bottoms that share a plane (frame
  heel, grip foot, magazine body) a millimetre apart. A slab's inward rounding folds over
  itself at an acute outline corner once it is deeper than the corner allows (the PM grip:
  clean at 4 mm, folded at 5); test the offset for self-crossings rather than raising
  `--eps`. A long concave flat n-gon under a baked bump draws a crease along the renderer's
  sliver triangle: triangulate it yourself (`BEAUTY`).
- QA every option, not only what the master shows: `tools/check_states.py` with the gun's
  `pictures_<gun>.json`.
- A change to `lib/weapon_kit`, a shared magazine or an attachment is checked on every gun
  built on it. A plain build (`build.py -- --out FILE`, no `--bake`, seconds a gun) writes no
  tracked file: hash it and the master with `tools/meshhash.py` and compare the two lists. Do
  the same after a rebase. It compares shapes only, so look at a picture if a finish changed.
  Run `git lfs pull` first, or the set materials' viewport colours differ.

## When it is approved

The gun goes on the website's armoury page: `skills/publishing/armoury-page`. The same goes
for a new option, variant or finish on a gun that is already there, and for a rework that
changes how it looks: take its pictures again.
