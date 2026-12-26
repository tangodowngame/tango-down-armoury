---
name: armoury-page
description: Put a new or changed weapon, attachment option or piece of kit on the armoury page of the Tango Down website (tangodowngame.github.io/armoury.html), with its pictures, specs, history and table of options. Use when a model has been approved and pushed, when an option or variant is added to a published gun, or when a published gun has been reworked and its pictures are out of date.
---

# The armoury page

The page shows every published item with pictures from all sides, what can be changed on it, the real
weapon's specs and history, and the model's size and triangles. It is in the website repository,
`tangodowngame/tangodowngame.github.io`, which is usually checked out beside this one.

| What | Where |
|---|---|
| Which pictures to take of a gun | `pictures_<id>.json` beside its `build.py`, in this repository |
| The pictures | `out/proofs/<id>/`, made by `tools/proof.py`, not committed |
| Name, calibre, size, triangles, picture captions | `tools/armoury.txt` in the website repository |
| Specs, history, options | `tools/armoury-facts.txt` in the website repository |
| `img/armoury/`, `js/armoury-data.js` | Written by the website's `tools/armoury.py`. Never edit them |

Both text files explain their format at the top. The `<id>` is the same in all of them.

## Before you start

- The owner has approved the model, and it is on this repository's `main`. The page links to its folder
  there, so an item that has not been pushed gives visitors a dead link.
- `git lfs pull` has been run here, or the pictures come out without textures.

## Steps

1. **List the pictures.** Write `pictures_<id>.json` in the gun's folder: one state for each option and for
   each folding or sliding part, and close-ups of what is worth seeing. `tools/proof.py` gives the format.
   A gun that is already published has the file; add a state when you add an option.
   `python3 -m unittest tests.test_pictures` checks it.
2. **Take them** from a textured master. Builds differ in how they load textures, so take the flags from the
   gun's line in `tools/build_all.sh`; a run with `--bake` overwrites tracked textures, which you then either
   mean to commit or restore.

   ```bash
   blender -b out/masters/rpg_7_master.blend --factory-startup --python-exit-code 1 \
     --python tools/proof.py -- weapons/launchers/rpg_7/pictures_rpg_7.json
   ```

3. **Look at `out/proofs/<id>/sheet.jpg`.** An option that needs another part to hold it (a red dot that
   mounts on the carry handle) floats if the state hides that part. `measured.json` lists the options that
   have no picture.
4. **Write the entry** in the website's `tools/armoury.txt`. Length and triangles come from `measured.json`.
   Choose the pictures that show something; the page does not need every close-up. The four standard views
   come first without being listed.
5. **Write the facts** in `tools/armoury-facts.txt`: the specs, the `Article:` they came from, a `Fit:` line for
   each thing that can be changed, and one or two short paragraphs of history. The figures are the real
   weapon's, for the version that was modelled. Leave a row out if no source gives it for that version. Check
   each sentence of the history against its source too: what you remember about a gun is often nearly right.
6. **Make the page** from the website repository, giving it the path to this one:

   ```bash
   python3 tools/armoury.py ../tango-down-armoury
   ```

   It says how many pictures it kept as published: those are the items you have no pictures of here, and
   they are left alone. It stops if an option names a picture the item does not have.
7. **Check it** with `python3 tools/news.py check`, then `python3 -m http.server 8000` and open
   `http://localhost:8000/armoury.html#/<id>`. Select every underlined option, and see that each caption says
   what its picture shows: a state's name is not proof (the HK21's `no_ammunition` still wears its empty box).
8. **Publish** by the website's `.agents/skills/webmaster/SKILL.md`. Pushing makes it public, so it needs the
   owner's yes. A new item is worth a news post; new pictures of an old one are not.

## Special cases

- **A version with a build of its own** (the M16A4 comes from the M4A1's folder with `--variant M16A4`) has its
  own `pictures_m16a4.json`, and the M4A1's entry takes its pictures with lines like `m16a4/hero: The M16A4`. A finish
  works the same way: the M21's green stock needs a `--bake --finish od` build (without `--bake` it
  comes out in walnut) and is photographed by `pictures_m21_od.json`.
- **Grenades, pouches, optics and helmets** may have one picture only: a line reading `only` in
  `armoury.txt` uses the `screenshot.png` beside the build. Give them a `pictures_<id>.json` when they have
  options worth showing (`tools/proof.py` works on any textured `.blend`).
- **Something the standard views do not suit** (the M203, whose master opens as a bare rifle, or a knife that opens
  beside its sheath): a line reading `listed` in `armoury.txt` leaves the four standard views out, and the first
  picture you list is the main one. `screenshot: caption` adds the `screenshot.png` beside the build.
- **A shared attachment** has an entry of its own and is also a `Fit:` choice of each gun that takes it.
- **Removing or renaming an item**: take it out of both text files and run `tools/armoury.py`, which deletes
  its pictures.

## Words

British English, plain, written for a player. No hype, and no jokes at the expense of real victims. Do not put
reference photographs on the page: every picture is of our own model.
