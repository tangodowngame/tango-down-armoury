# Skills

How the models here are made and checked, written for an agent or a person picking up the
work. Read `weapons/weapon-authoring` (or `equipment/kit-authoring`) first; it sends you on
to the others.

- `weapons/weapon-research/`: references and published dimensions for a gun, with the views
  still missing (Node fetcher in `scripts/`).
- `weapons/weapon-authoring/`: building a gun as code on `lib/weapon_kit`, from references to
  a baked master, and what the owner has corrected.
- `weapons/reference-measuring/`: measuring reference photographs into a gun's `frame.py`
  and checking a build's outline against them (`tools/refmeasure.py`).
- `equipment/kit-authoring/`: building a grenade, gadget, pouch or optic on
  `lib/kit_common.py`, high source baked onto a mid-poly mesh.
- `armour/model-study/`: measuring a licensed reference model (FBX, glb, OBJ) into numbers a
  build can use, and comparing each build with it (`tools/modelstudy.py`). Helmets and
  other armour are then built as kit (`equipment/kit-authoring`).
- `qa/blender-asset-qa/`: the mesh QA the baked equipment builds run (`scripts/qa_check.py`)
  and the review sheets.
- `workflow/model-queue/`: working through a list of models with one worker each: the brief,
  the checks before a model counts as done, joining branches and publishing the batch.
- `publishing/armoury-page/`: putting an approved model on the website's armoury page, with
  its pictures (`tools/proof.py`), specs, history and options.

Exporting to the game (variants, rigs, clips, shipping) lives in the game repository.
