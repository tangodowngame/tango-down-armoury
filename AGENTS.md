# Agent guide

Tango Down Armoury generates combat gear for Blender from Python: guns, equipment, armour and other kit. Start with [README.md](README.md) for setup, project layout and build conventions. Run commands from the repository root.

## Choose the relevant guide

Read each relevant `SKILL.md` file directly. Installation is not required:

- Weapons and shared weapon parts: [weapon authoring](skills/weapons/weapon-authoring/SKILL.md). Start with [weapon research](skills/weapons/weapon-research/SKILL.md) for a new weapon.
- Grenades, devices, optics and pouches: [kit authoring](skills/equipment/kit-authoring/SKILL.md).
- Helmets, vests and plates (`armour/`): kit authoring, with `kc.category("armour")`. Rebuilding from a reference model: [model study](skills/armour/model-study/SKILL.md).
- To show a build in the owner's open Blender: `python3 tools/live_preview.py <file.blend|glb>`.
- Reference measurements and silhouette comparisons: [reference measuring](skills/weapons/reference-measuring/SKILL.md).
- Any created or changed mesh: [asset QA](skills/qa/blender-asset-qa/SKILL.md). Run the checks and inspect the review images.

[skills/README.md](skills/README.md) describes the game repository boundary.

## Working in this repository

- Use Blender's Python for scripts that import `bpy`. The README lists the supported Blender version and Git LFS setup.
- Keep generated builds in `out/` and reference material in `refs/`. Both directories are ignored by Git.
- Pictures for anyone to look at (renders, stills, review sheets, overlays) are not kept in `out/` or anywhere else on disk; the owner's order of 10 December 2026 is that they live on the Tango Down Studio only. Read each one, upload it to the studio item it belongs to (the game's `studio-worker` skill has the call; ask for or create an item if there is none), then delete it, including what a build writes into `out/` by itself. The JSON and text beside a picture stay.
- Check the effects of build flags before running them. Baking can overwrite tracked textures. `tools/build_all.sh` also rewrites screenshots.
- Run `python3 -m unittest discover -s tests -v` to check batch-build paths without baking.
- For changes to `lib/refmeasure/` or `tools/refmeasure.py`, run:

  ```bash
  blender -b --factory-startup --python-exit-code 1 --python tools/refmeasure.py -- selfcheck
  ```

- For shared kit changes, use the relevant authoring guide to identify affected assets and checks. Report any checks or visual reviews that you did not run.
