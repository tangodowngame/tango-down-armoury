---
name: model-study
description: "Study a third-party 3D model (FBX, GLB, OBJ, .blend) so it can be rebuilt as code, with tools/modelstudy.py: loose parts, texel density, thickness, planar sections and lathe profiles in millimetres, orthographic views with a mm grid, and a compare gate (slice extents, outline distance, silhouette IoU) for the rebuild. Use when rebuilding armour or kit from a licensed reference model, reading its proportions, naming its parts, or checking a build against it."
---

# Model study

A reference model is measured, never copied: its numbers go into a build written as code on
the Armoury's kits. `tools/modelstudy.py` does the measuring and the checking. It is to a
reference model what `weapons/reference-measuring` is to a reference photograph.

## Licence first

Use a model only if its licence allows it (CC0 or CC-BY; not CC-NC, not "free to download"
without a licence). Write the author, the licence, the source URL and the date into the
build's header and into the report you hand back; CC-BY needs the credit shipped. Keep the
file in `refs/`, not in Git. Rebuilding from measurements is the point; do not export the
mesh into the game.

## Commands

Run with Blender's Python (numpy is bundled). Put options after the file names. Output goes
to `out/armour/study/<stem>/`, or `--out DIR`; each command prints one `MODELSTUDY_JSON {...}`
line, and exits 1 when `ok` is false. Once read, its pictures go to the studio item and are
deleted; the report and JSON stay.

```bash
M="blender -b --factory-startup --python-exit-code 1 --python tools/modelstudy.py --"
$M report   refs/helm/helm.fbx --forward=-Y
$M sections refs/helm/helm.fbx --forward=-Y --axis all --count 12 --objects Sphere.001:0
$M views    refs/helm/helm.fbx --forward=-Y --objects Sphere.001:0
$M compare  refs/helm/helm.fbx out/armour/helmet.glb --forward=-Y --objects Sphere.001:0 --gate
```

Everything is in one frame: **millimetres, X to the model's right, Y forward, Z up**, which is
the game frame (`kc.game(x, y, z)`) seen from Blender. `--up Y` and `--forward` say how the
file lies (`--forward=-Y`, with the `=`, because `-Y` looks like an option). `--objects`
keeps objects (globs) or parts: `Name:3,5`; part numbers come from `report.md`.

- `report`: per object the triangles, bounds, materials with image sizes and roles, UV
  coverage, overlap and texel density; every loose part (welded by position, so a UV seam does
  not split it) with bounds, centroid and thickness; nearest-surface stand-off between parts.
- `sections`: slices at evenly spaced positions along `--axis x|y|z|all` (or `--at MM ...`),
  plus the sagittal (x=0) and coronal (y=0) mid-planes. `sections.json` has every loop as
  points, the extents and a `wall_estimate_mm`; the mid-planes also have `outer_profile`, the
  outermost radius at each 2 mm of height on both sides of the axis, as `[r, z]` for a lathe.
  `sections_*.svg` draw them on a 10 mm grid. `--centre MM` moves the lathe axis; `--mid centre`
  slices the bounds centre instead of the file's origin.
- `views`: front, back, left, right, top, bottom and a front-right quarter at 1024. `sil_*` is
  the clean flat silhouette, `shaded_*` the textured pass, `grid_*` the shaded pass with a 10
  mm grid (50 mm lines numbered in world mm) and the bounds box in red. `views.json` gives, per
  view, which axis it looks along, what image right and up are, pixels per mm and where the world
  origin falls, so a build's render can be laid over the picture.
- `compare REF BUILT`: slices both at the same planes, the build moved so its bounds centre
  meets the reference's (`--align bounds`; `origin` leaves it; `--built-shift X Y Z`). Per slice:
  extent deltas (build minus reference) and outline distance (mean, p95, max); per view:
  silhouette IoU via `lib/refmeasure`, with `overlay_*.png` (blue reference only, red build
  only) and the worst stations. `--built-up`, `--built-forward` and `--built-objects` describe
  the build; they default to the reference's axes and to every object.

## The loop

1. **Report.** Open `report.md`. Name the parts from their bounds and centroids, then render
   a few at a time (`views --objects Name:1,2 --views right,bottom`) to check the names.
   Drawn-in goggles, straps and liners are not the shell; leave them out of the profile.
2. **Front.** Run `views`, find the front (the visor, a brim, a buckle) and set `--forward`
   so it is +Y. Read the PNGs, not just the numbers.
3. **Sections.** Twelve z slices, the mid-planes, and y slices for anything that varies front
   to back. Put the outer profile in the build as stations, with the source and slice in a
   comment. Rim and brim heights come from the y slices (`extents` minimum z by y).
4. **Build, then compare** after every change. A first block-out passes at IoU 0.93 and extents
   within 5 mm; a finished shell at IoU 0.97 on front, side and top, slice extents within 3 mm
   (or 2%, whichever is larger) and mean outline distance under 2 mm. Read `overlay_*.png`
   and `compare_*.svg` for where; the numbers say how much.
5. **Say what the model cannot settle** (the inside of a closed part, hidden thickness).

## What to measure on armour

Shell outer profile in the sagittal and coronal planes and at 12 heights; width and length
at the widest slice; crown height; rim height along the length (front, side, back), and
whether the rim flares out or rolls in (compare `r` at the rim with the widest `r`); ear
cut and nape (the rim in the y slices); wall thickness at crown, side and back; cover
thickness and seam ridges standing off the shell; suspension stand-off (`part_stand_off`);
strap paths (a strap is a part: take its centreline from the loops of its slices).

## Pitfalls

- **Whole-model numbers include the kit.** A hanging chinstrap added 100 mm to a helmet's height.
  Restrict to the shell before reading any profile.
- **A plane through vertices breaks a slice.** A mirrored model has vertices on x=0; the tool
  nudges the plane 0.01 mm. Do not try to read 0.1 mm detail from a slice.
- **Wall thickness.** `wall_estimate_mm` is along the plane, so it reads high on a slope
  (several times too high at a crown). The normal-ray `thickness` in `report.md` is nearer, but low-poly facets
  spread it wide: quote the median with the p10 to p90.
- **Textures come from beside the file.** FBX files keep the artist's paths; the tool searches
  the file's folder and its parent. Missing images show as size 0 in the report.
- **Imports bring the default scene.** A `.blend` saved from `--factory-startup` has a 2 m Cube;
  filter with `--built-objects`, or the compare finds a build 2 m wide.
- **Units and rotation.** The importers apply them, and the tool bakes the world matrix. A
  model that is 10 or 100 times off needs fixing in its source file, not in the tool.
- **IoU says how much, not where**, as in `reference-measuring`. A shell with the right outline and the
  wrong wall or rim can score 0.97; read the sections.
- **Silhouettes see no inside.** Compare an open shell's slices as well as its views.

## Worked example

The CC0 PASGT-pattern helmet by miloko73 (Polish wz.2005, `helm_wz2005.fbx`): two meshes, the
camo shell `Sphere.001` and the kit (`Sphere`). Its front is -Y in the file (`--forward=-Y`).
Shell `Sphere.001:0` is one 810-triangle solid, 241 wide, 267 long, 191 high, flat rim along the
sides and back, rising to the front. `report.md`, `sections.json` and the views for it are in
`out/armour/study/helm_wz2005_shell/`.
