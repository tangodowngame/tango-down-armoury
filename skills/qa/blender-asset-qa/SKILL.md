---
name: blender-asset-qa
description: Review gate for any mesh built or changed in Blender. Detects z-fighting, floating or detached parts, inverted or inconsistent normals, non-manifold or open geometry, degenerate faces, duplicate vertices, n-gons, unapplied scale, UV problems and material or texture errors, and renders review sheets. Use before calling any weapon or equipment model done.
license: MIT
metadata:
  author: blender-agent-skills
  source: "https://github.com/EL4CTEO/blender-skills, release v1.3.4; comments and docstrings removed, and _bpyx.parser no longer reads the docstring"
---

# Asset QA (review gate)

Never assume a generated or edited mesh is correct. Check it with numbers, then look at it.

The baked equipment builds run it: `kc.qa(objects)` in `lib/kit_common.py` imports
`scripts/qa_check.py` from this folder (or from `BLENDER_ASSET_QA` if set) and prints
`kit: QA pass=...`. A weapon build does not; run it on the master yourself.

## Procedure

1. **Automated check**, passing one asset's objects together:
   `blender -b out/masters/mp5_master.blend --factory-startup --python skills/qa/blender-asset-qa/scripts/qa_check.py -- --objects <every visible mesh> --profile game`
   Profiles: `game` (default), `render` (lenient), `print` (watertight). `--no-uv` until a
   texturing pass has made UVs.
2. **Fix every entry in `errors`** (table below), then run it again until `"pass": true`.
   Each warning is either fixed or accepted, with the reason given in the report.
   Then every option: `blender -b MASTER.blend --factory-startup --python-exit-code 1 --python
   tools/check_states.py -- <folder>/pictures_<id>.json` runs the same check on each state in
   the picture list, and names objects that no state shows.
3. **Look, always**: `scripts/review_shots.py -- --objects ... --mode random` (one colour
   per object, so detached pieces stand out), then `--mode wire` for topology. It writes
   `review_sheet.png` beside the `.blend` unless `--out` says otherwise. Open the picture.
4. Report triangles per object, what was fixed and the warnings accepted.

## What each finding means, and the fix

| Finding | Cause | Fix |
|---|---|---|
| `zfighting` A<->B | two surfaces facing the same way within `--eps` (1 mm) that overlap | delete the hidden one, offset it 2 to 5 mm along the normal, or Boolean or merge them |
| `back_to_back` | faces touching with opposite normals (boxes glued face to face) | delete the hidden faces (wasted triangles, bake artefacts) |
| `floating` | island or object touching nothing within `--tol` | make it touch, bridge it, or join and merge |
| `enclosed` | part wholly inside another, not touching | usually fine; confirm it is meant |
| `inside_out_islands` | closed part with normals pointing in | `mesh.normals_make_consistent(inside=False)` on that part |
| `inconsistent_normals_edges` | neighbouring faces wound opposite ways | recalculate normals; if it stays, look for non-manifold seams |
| `nonmanifold_edges` / `wire_edges` | more than two faces on an edge, or stray edges | dissolve or delete the extra faces; `delete_loose` |
| `boundary_edges` | open holes (bad for bakes) | fill or cap |
| `degenerate_faces` / `zero_length_edges` | collapsed geometry | `dissolve_degenerate(threshold=1e-4)` |
| `duplicate_verts` | unwelded seams | `remove_doubles(threshold=1e-4)`; check UV seams after |
| `ngons` | faces with more than four sides | triangulate locally; fine only on flat hard-surface faces |
| unapplied or negative scale | object transform | `transform_apply(rotation=True, scale=True)`; negative scale flips normals on export |
| `uv_maps: 0`, zero-area UV, overlap | missing or bad unwrap | unwrap again |
| `ground_z` not 0 | asset floats or sinks | expected here: a weapon's origin is the grip point and an item's is its socket |
| faces on an empty or missing slot | material removed or index out of range | assign a material |
| `feeds [...] but is sRGB` | normal, roughness, metallic or AO map tagged as colour | `image.colorspace_settings.is_data = True` |
| missing texture file | broken path | relink or pack |
| unused slot, Non-Color base colour | leftovers, wrong tag | remove the slot; base colour and emission are sRGB |

## What the script cannot judge

- **Silhouette and proportions** at the distance the model is seen from, against the
  references and the real size (`ob.dimensions`).
- **Shading**: smoothing across hard edges, pinching at poles on curved surfaces.
- **Intersections that look wrong** even though they are attached.
- **Hidden geometry** that wastes triangles.
- **Material assignment**: slots and colour spaces are checked; whether each part got the
  material it should have is not.

## Tuning

- `--eps` is the z-fighting distance. A finished model passes at the default 1 mm: move pin
  heads, plates and levers further out or in, or delete the hidden faces. A lower value (0.0002)
  helps to find a fault on very small parts, but passing there is not a pass.
- `--tol` is the contact tolerance for detached parts.
- `--no-modifiers` checks the base mesh. By default the evaluated mesh is checked, which is
  what gets exported.
- Above `--max-tris` (300k) the z-fighting and floating checks are skipped: check a high
  source part by part.

## Found in use

- `qa_check.py` checks the **selected** objects whenever anything is selected, whatever you
  meant. A build that leaves its last texture set selected gets a QA of that set only (one
  MP5 run checked 4 parts of 22 and passed). Always pass `--objects` naming every visible
  mesh, and compare the count it reports with the scene's.
- Blender writes the `.blend` file's full path into the PNGs it renders. `tools/screenshot.py`
  turns that off; a picture made any other way must not be committed without checking for it.
- Two builds are compared with `tools/meshhash.py`: same names, counts and shapes means the
  same model.
