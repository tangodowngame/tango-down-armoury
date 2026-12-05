# Agentic weapons for Blender

The weapons and equipment of Tango Down, each one built in Blender by Python code and nothing
else. No model in here was drawn by hand or imported: a build script and its modules make the
meshes, the procedural finishes bake the textures, and a headless Blender does the work.

Every folder holds one model: its `build.py`, its part modules, its `textures/` and a
`screenshot.png` rendered from what the code built.

```
lib/
  weapon_kit/          shared by every gun: master frame, primitives, scene, finishes,
                       UV packing, baking, review renders
  kit_common.py        shared by the equipment: primitives, materials, high-to-low bake, glb export
  gadget_primitives.py the plain gadgets (no bake)
weapons/
  magazines/           the shared magazines (STANAG, C-Mag, G3, P90, FAL, AK 7.62 and 5.45 and options)
  pistols/             glock_17, hk_usp, makarov_pm
  smgs/                hk_mp5, imi_uzi, fn_p90, skorpion_vz61
  rifles/              colt_m4a1, ak_family (AKM, AK-74, AKS-74U), fn_fal
  marksman/            hk_psg1
  shotguns/            remington_870
equipment/
  grenades/            frag_nato, frag_warsaw, flashbang, smoke_nato
  optics/              binoculars, goggles
  devices/             heartbeat_sensor, breaching_charge, door_camera
  pouches/             pouch_medkit, pouch_electronics
tools/
  build_all.sh         builds everything into out/ and renders every screenshot
  screenshot.py        the product still of one built model
```

## Running

Blender 5.3, always with `--factory-startup` so no add-on of yours loads. Textures are in Git
LFS: `git lfs install` before cloning, or `git lfs pull` after.

```bash
tools/build_all.sh                   # everything (an hour or so: most of it is baking)
tools/build_all.sh hk_mp5 flashbang  # just these

blender -b --factory-startup --python weapons/smgs/hk_mp5/build.py -- --bake --out out/masters/mp5_master.blend
blender -b --factory-startup --python equipment/grenades/frag_nato/build.py -- --tag v1 --bake
```

Each `build.py` reads its options in its `main()`. Everything a build writes goes
under `out/` (git-ignored): weapon masters in `out/masters/`, equipment `.blend` and `.glb`
files in `out/equipment/`, logs in `out/logs/`.

## Weapons

A weapon's master frame is metres, muzzle along -Y, top +Z, the left side +X, the origin on
the trigger hand's grip point. Each option (stock, sight, suppressor, magazine) has its own
collection, hidden on the master; moving parts are their own objects with their origins on
their pivots.

Textures are 2K sets per weapon (`<set>_bc.png` base colour, `_orm.png` occlusion, roughness
and metallic, `_n.png` normal). `--bake` bakes them again from the procedural finishes and
writes them into the weapon's `textures/`; a build without it loads what is there. Only a
baking build should write a master, since UV packing can differ from run to run.

The shared magazines are models of their own: only `weapons/magazines/build.py` bakes their
sets (and saves each one's UV layout beside it), and a gun loads them without baking.

Two things are different from the rest:

- **Fitted geometry.** Some parts are geometry fitted from freely licensed (CC0) models and
  stored here as Python data, not as the models: the M4A1's parts
  (`weapons/rifles/m16_family`), the AK family's trigger, guard, selector
  and grips (`weapons/rifles/ak_family/akm/fitted_parts.py`) and the STANAG body
  (`weapons/magazines/magazines/stanag30_mesh.py`). No original model file is in this
  repository; these are what a build made of them, captured once.
- **The AK family's textures** carry a paint projected from a CC0 model's texture maps. That
  projection needs the original maps, so it is not here: `build_all.sh` only loads the AK sets,
  and an AK `--bake` gives the procedural finish without that paint. Likewise the AK
  magazines' mouldings bake as flat colours (the mean of the original maps).

## Equipment

Built in the game's axes through `kit_common.game()` (up +Y, forward -Z; Blender is Z up). A
high-detail source is baked onto a mid-poly mesh at 1024 (2048 for the heartbeat sensor's
legends); `--bake` bakes, exports the `.glb` and writes the baked images to the item's
`textures/`. Sockets (`socket.hand`, `socket.pin`, `socket.spoon`, `socket.attach`,
`socket.face`, `socket.eye`, `socket.head`) are empties exported as glTF nodes. Grenades keep
their spoon and pin as child meshes pivoted where they turn.

The breaching charge and the door camera, and the first flashbang and frag
(`build_primitive.py`), are plain primitives with flat materials: no textures.

The baked kit builds run the asset QA in `skills/qa/blender-asset-qa/scripts`; set
`BLENDER_ASSET_QA` to another folder holding `qa_check.py` to use that one instead.

## Skills

How to research, build and check a model is written up as skills: start at
[`skills/README.md`](skills/README.md).

## What is not here

The game's export (variants to glb, rigs, animation clips, sockets for the game's
catalogue), the reference photographs and models the shapes were measured from, and the
worn kit fitted to the game's character. The `--review` options compare against reference
pictures under `refs/` or `out/` that you would have to supply.
