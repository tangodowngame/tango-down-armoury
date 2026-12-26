---
name: model-queue
description: Work through a list of models (guns, equipment, armour) with one worker per model, from a written queue to a reviewed batch on main and on the website. Use when the owner asks for several models at once, wants guns built while they are away, or asks for workers in parallel, and when joining, checking or publishing a batch.
---

# Model queue

How fifty models were built in December 2026: one driver keeps the list and does the checking,
and each model gets a fresh worker. For one model, `weapons/weapon-authoring` or
`equipment/kit-authoring` is enough.

## Before the first model

1. Agree the list with the owner: which variant of each, which options, and what is out.
2. Gather all the references first (`weapons/weapon-research`), with the views still missing, so
   that no worker needs the network.
3. Keep the queue in a file under `out/`, one entry a model: id, order, what to build, what it
   shares, status (queued, building, review, approved, blocked), the commit it started from.
   The work can then stop anywhere, and another session can carry on.
4. Put a model after the one whose parts it uses: the VSS waited for the AS Val, the RPK and
   AK-103 for the AK-47.

## One model, one worker

Give each worker its row of the queue, its references, its own git worktree and branch, and the
guides to read. Say in the brief:

- its budgets, and the nearest finished model to follow;
- that shared shapes go in `lib/weapon_kit`, `weapons/magazines` or `weapons/attachments`, in new
  files, and that an existing mesh or texture may not change;
- to list every option and moving part in `pictures_<id>.json` before taking pictures, and to run
  `tools/proof.py` and look at the sheet beside the references;
- to run builds in the foreground: a worker that ends its turn during a bake may never wake;
- to commit as soon as the model is right, and to begin each command with a `cd` to its own tree;
- to report what it guessed, what is wrong and which checks it did not run.

Two workers at a time suited one laptop, with two Blender processes at most and models that
share nothing being built side by side.

## Checks before a model counts as done

Run them yourself on the finished master. Workers reported passes that had looked at the
selected objects only.

1. `tools/check_states.py` with the picture list: every state passes.
2. The exported glb read back: same objects, triangles and size, and every material has a picture.
3. `python3 -m unittest discover -s tests`.
4. `git diff <start>..HEAD`: nothing from `refs/` or `out/`, no name or path from this computer,
   PNGs in LFS, no existing texture or shared file changed without a reason.
5. If shared code changed, `tools/meshhash.py` on the guns that use it.
6. The sheet beside the best photo, then the hero and right-side pictures full size. Is the gun
   known at a glance? Is a part floating, boxy, missing or too clean? Are the published lengths
   within 5 mm?

Send faults back to the same worker, twice at most. After that, keep the model and list the fault
for the owner. Write what went wrong in one line, and give the next worker those lines; when the
batch is approved, move the ones that will matter again into these guides.

## Joining the branches

Rebase one lane on the other between models, never while a worker is in it. The usual conflict is
two added lines side by side, in `README.md`, `tools/build_all.sh` or a register: keep both. Then run the
unit tests, build a gun plain from each register that had a conflict, and compare it with its master.

## Publishing the batch

- The owner reviews the pictures and says which models go in. A yes covers the models they were shown, not
  the ones after.
- Check all the commits together, rebuild the batch plain and compare it with the masters, and only then
  fast-forward `main` and push.
- Add the models to the website: `publishing/armoury-page`.

## On a laptop

Closing the lid on battery power puts it to sleep, whatever keeps the screen awake. Start no new
model under 20% unless it is charging, and commit what there is under 12%.
