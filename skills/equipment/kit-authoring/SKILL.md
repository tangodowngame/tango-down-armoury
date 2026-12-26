---
name: kit-authoring
description: Model a small piece of equipment (grenade, gadget, pouch, goggles, binoculars, handheld device) headlessly in Blender by Python code, from a high-detail source baked onto a mid-poly mesh, with sockets, QA, glb export and iteration stills. Use when adding or reworking a grenade in weapons/grenades/ or a pouch, eyewear or hand-sized gadget in equipment/.
---

# Kit authoring

The worked examples live in `weapons/grenades/<item>/build.py` for grenades and
`equipment/<class>/<item>/build.py` for optics, devices and pouches, each on the shared helpers in
`lib/kit_common.py`: primitives in game axes (`game`, `cylinder`, `lathe`, ...), materials
(`pbr`, `hex_colour`, `variation`, `bump`, `edge_wear`), `socket`, `bake_high_to_low`,
`export_glb`, `render_iteration` and `qa`. Output is `out/equipment/<name>.blend` and
`.glb`; with `--bake` the baked images are also written to the item's `textures/`. The
plain gadgets (`lib/gadget_primitives.py`, the breaching charge, the door camera and the
`build_primitive.py` of the first frag and flashbang) are primitives with no bake.

A new item gets its own folder in the right class with `build.py`, `textures/` and
`screenshot.png`, and a line in `tools/build_all.sh`. Once the owner approves it, it goes on the
website's armoury page (`skills/publishing/armoury-page`), and again whenever its looks change.

## The loop

- `blender -b --factory-startup --python weapons/grenades/frag_nato/build.py -- --tag v3 [--bake]`.
  Always pass `--factory-startup`, or your own add-ons load.
- Without `--bake` it renders the high source; with it, it bakes, runs QA on every low mesh,
  exports, saves and renders a `baked` still.
- `render_iteration` writes numbered quarter, side and top stills into
  `out/equipment/<name>/iterations/frames/`, with name, tag, size in mm and triangles burnt
  in. Read every still before the next change; one fix per iteration.
- Have someone with fresh eyes review the stills against the real object before the final
  bake: an independent review found real defects on every item (mirrored lettering, sockets
  without rotation, a lanyard that was a line).
- Measuring a reference photo, or a still's outline against it: `weapons/reference-measuring`.
- Budget: 1,500 to 3,000 triangles for a throwable, 2,000 to 4,000 for a pouch, gadget or
  goggles, up to 5,000 for binoculars. Textures are 1024; the heartbeat sensor went to 2048
  for its legends and its glb is 5.9 MB against about 2 MB for the rest; the owner accepted
  that. Go above 1024 only when small text needs it.
- Axes: the game's, through `kc.game(x, y, z)` (up +Y, forward -Z; Blender is Z up).

## Blender 5.3 facts

- Engine ids are `BLENDER_EEVEE` (no `_NEXT`) and `CYCLES`, though the enum listing in a bare
  script shows only EEVEE. The view transform `Standard` sets fine though it is not listed
  either.
- Compare nodes with `==`, never `is`: every access hands out a new wrapper, and a bake then
  fails with "No active and selected image texture node".
- There is no metallic bake and a diffuse colour bake gives black for metal: base colour,
  roughness and metallic go through an emission swap, only the normal is `NORMAL`.
- EEVEE ignores the Bevel node, so edge wear shows only on baked stills. Emission is not
  baked: paint screens and LEDs into base colour.
- The first Cycles bake after a Blender update compiles Metal kernels for about three
  minutes; it is not a hang. Later bakes take about 5 s.
- `kc.bump(axis=...)` takes Blender axes: game Z is Blender Y.

## What went wrong, so it need not again

- **Bake cage.** The default 3 mm extrusion reaches the next part on anything grenade-sized.
  Small parts wanted 0.3 to 0.9 mm with a ray distance of about 1.3 mm. A thin low strip
  that sags inside the high one (a lever whose crown chord cut 0.3 mm in) bakes diamond
  patches; give it more points across or a flatter curve.
- **QA.** Faces closer than 1 mm and facing apart are flagged back to back: stop an inner
  part 1.2 mm short, or delete the hidden face on the low mesh only. Coplanar faces of two
  parts are z-fighting errors. Triangulate small caps to quiet the n-gon warning. "Lowest
  point below zero" is expected: the origin is the socket, not the base. See
  `skills/qa/blender-asset-qa`.
- **UV density.** Smart UV gives hidden cavities and inner tubes as much room as the skin; on
  the flashbang 44% of the sheet was idle. Shrink hidden islands and unwrap a cylinder wall
  as one straight strip, so lettering gets 5 px/mm. Text under about 4 mm tall is not
  legible at 1024.
- **Lettering.** macOS has no stencil font: build stencil glyphs from boxes with bridges, as
  `stencil_text` in `weapons/grenades/smoke_nato/build.py` does. Check text from the side
  it is read on: the Warsaw frag's glyphs on its curved wall came out mirrored and in the
  wrong order.
- **Sockets need rotations, not just positions.** Give each a meaningful axis (pull
  direction for the pin, lever tangent for the spoon, +Z out of a screen or pouch front)
  and read the written glb back to assert names, hierarchy and axes, as `verify_glb` in
  `weapons/grenades/frag_nato/build.py` does. Every `socket.*` empty in the scene is
  exported, and the magenta balls in stills are markers only, not geometry.
- **Socket axes** (the owner's ruling, 1 December 2026). A socket that places the item on
  something has +Z out of the surface: `socket.face` (a gadget on a door) and
  `socket.attach` (a pouch on a vest or belt). A socket someone looks along has -Z forward,
  the camera's way: `socket.eye` (binoculars) and `socket.head` (goggles). Say which in the
  brief, or each builder guesses.
- **Moving parts.** Every grenade has its spoon and its pin as child meshes, pivoted where
  they turn, so a throw can fling the spoon and the pull take the pin (the owner's ruling,
  1 December 2026). Bake on the joined mesh and split it after by a per-face attribute, so
  the parts share one texture set; `weapons/grenades/frag_nato/build.py` is the pattern.
  Bake each piece apart from the others (move it away, or bake in two passes and merge by
  UV mask, as `weapons/grenades/flashbang/build.py` does): baked in place, the body's
  cage catches the lever and leaves a steel stripe on the paint, which shows once the spoon
  has flown. Pivot the spoon on its hinge, where it actually turns.
- **Fabric.** Softness comes from the high source, not the low silhouette: bowed sides, a
  sagging top and puckers fanning from seam corners (keep them inside the bake cage) bake
  into the normal map and read as cloth. A low mesh with no bow at all reads as a hard case.
  Webbing, patches and straps standing off the body need a 3 mm cage and 6 mm ray distance
  to reach; that same cage smears coils of cable into each other.
- **Transparent parts.** A goggle lens is its own low mesh with an alpha-blended material
  that is not baked; bake the rest, then add the lens before export.
- **Overlapping UVs for tiling.** The goggle strap tiles its weave by overlapping UVs, and
  the bake keeps whichever face it draws last, so the build orders faces to put the clean
  ones last. Change the strap geometry and dark marks can come back.
- **Packing.** First-fit packing used about half the sheet on the pouches (0.5 mm a texel on
  the body). Fewer, larger islands are the cheapest way to sharper fabric.
- **Linear numbers into an sRGB picture.** Linear values written into an image tagged sRGB
  made an olive vest near black (0.060 read as 0.005). `kc.hex_colour` gives linear values,
  for shader inputs; a painted picture tagged sRGB takes the sRGB values.
- **Recolouring by tint.** Keeping a part's old black brightness and adding a hue leaves it
  reading black. Give the base cloth the new colour's own value; shade binding a step darker
  and stitching a step lighter.
- **One item, two mounts, two sockets.** The goggles are worn on the face and pushed up on a
  helmet. Moving `socket.head` 17 mm to fit the operative's face also moved them on the helmet,
  under its brim. Give each mount its own socket (`socket.head` on the face, `socket.mount`
  mating the helmet's `socket.goggles`) and check both poses after any change to either.
- **A glb cannot hide a part.** An item with two forms (cuffs flat or closed, a knife in or out
  of its sheath, a set of smoke colours) needs one glb for each form, or each part as its own
  glb with a common origin or socket. Decide this before the build, and list every glb in
  `tools/build_all.sh`.
- **Straps that change shape per mount are shape keys.** The goggles strap has a basis (face,
  no helmet), `on_helmet` and `face_over_helmet`, exported as glTF morph targets on the same
  topology, so the logo UVs hold. The game sets one to 1. Build them against the real helmet
  glb with a BVH and report the minimum and maximum gap to the shell.
- **Camouflage comes from the game's library, never invented.** Patterns and colours are in
  `tango-down-assets/materials/camo.yaml` with the code in `tango-down/blender/tools/materials/camo.py`;
  sample them by 3D position so shapes run across texture seams. The colours are albedo for the
  game's light (OD is `#2b2d1b`), so a plain colour picked by eye reads too bright beside them.
  A pattern drawn from memory came out German rather than US M81.
- **glb images are JPEG 95.** `kc.export_glb` sets `export_image_quality` (the older
  `export_jpeg_quality` is ignored). jMonkeyEngine 3.7 reads only PNG and JPEG inside a glb.
- **Read the stills, trust nothing else.** Every defect the reviews caught was visible in a
  still the builder had already rendered.
