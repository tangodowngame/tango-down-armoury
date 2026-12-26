"""Take the review pictures of a built model: eight standard views, its options and moving parts, and close-ups.

  blender -b MASTER.blend --factory-startup --python-exit-code 1 --python tools/proof.py -- weapons/launchers/rpg_7/pictures_rpg_7.json [--draft]

MASTER.blend must be textured. Writes out/proofs/<id>/, where <id> comes from the name pictures_<id>.json:
  hero right_hero left right front rear top under .jpg   the standard views
  state_<name>.jpg, close_<name>.jpg                     one for each entry in the file
  sheet.jpg                                              all of them on one page
  measured.json                                          size, triangles, and options that have no picture
--out DIR writes to DIR/<id>/ instead; --draft is smaller and quicker. The blend file is never saved.

The file lists what to photograph besides the standard views:
  {"states": [{"name": "stock_folded", "show": ["Col"], "hide": ["Col"],
               "move": {"Object": {"turn": [[0, 0, 1], 180], "slide_mm": [0, -185, 0]}}}],
   "closeups": [{"name": "receiver", "objects": ["Object"], "dir": [0.85, -0.38, 0.32], "zoom": 1.0}]}
"show" and "hide" take names of collections or objects. "turn" is an axis and degrees about the object's
origin. Every field but "name" (and a close-up's "objects") may be left out.
"""
import json
import math
import pathlib
import re
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))
from weapon_kit import studio  # noqa: E402

HERO = (.85, -.38, .32)
VIEWS = {"hero": HERO, "right_hero": (-.85, -.38, .32), "left": (1, 0, 0), "right": (-1, 0, 0),
         "front": (.45, -1, .25), "rear": (.5, 1, .3), "top": (.02, 0, 1), "under": (.35, -.1, -1)}
SCENE = bpy.context.scene


def visible():
    bpy.context.view_layer.update()
    return [o for o in SCENE.objects if o.type == "MESH" and not o.hide_render and o.visible_get()
            and not any(c.hide_render for c in o.users_collection)]


def meshes(objects):
    """Each object's evaluated mesh with its world matrix, freed again afterwards."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for ob in objects:
        ev = ob.evaluated_get(depsgraph)
        yield ev.to_mesh(), np.array(ev.matrix_world, np.float32)
        ev.to_mesh_clear()


def points(objects):
    found = []
    for mesh, world in meshes(objects):
        co = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", co)
        found.append(co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3])
    return np.concatenate(found)


def triangles(objects):
    total = 0
    for mesh, _ in meshes(objects):
        mesh.calc_loop_triangles()
        total += len(mesh.loop_triangles)
    return total


def size(objects):
    p = points(objects)
    return dict(zip(("width", "length", "height"), (round(float(n) * 1000, 1) for n in p.max(0) - p.min(0))))


def shoot(path, direction, objects, zoom, draft):
    d = Vector(direction).normalized()
    p = points(objects)
    middle = Vector((p.min(0) + p.max(0)) / 2)
    right = (-d).cross(Vector((0, 0, 1)))
    right = right.normalized() if right.length > 1e-3 else Vector((0, 1, 0))
    flat = p - np.array(middle)
    wide, high = (2 * np.abs(flat @ np.array(axis)).max() for axis in (right, right.cross(-d)))
    w, h = (900, 563) if draft else (1600, 1000)
    studio.look(SCENE, str(path), middle, d * 2.5, ortho=max(wide, high * 1.6) * 1.08 / zoom, w=w, h=h)


def named(name):
    found = bpy.data.collections.get(name) or bpy.data.objects.get(name)
    if found is None:
        sys.exit(f"proof: no collection or object called {name}")
    return found


def pose(entry):
    """Shows, hides and moves what one entry asks for; returns how to put it all back."""
    things = [*bpy.data.collections, *(o for o in bpy.data.objects if o.type == "MESH")]
    was = [(t, t.hide_render, t.hide_viewport) for t in things]
    moved = []
    for key, hidden in (("hide", True), ("show", False)):
        for name in entry.get(key, []):
            thing = named(name)
            thing.hide_render = thing.hide_viewport = hidden
    for name, move in entry.get("move", {}).items():
        ob = named(name)
        bpy.context.view_layer.update()
        moved.append((ob, ob.matrix_basis.copy()))
        pivot = Matrix.Translation(ob.matrix_world.translation)
        change = Matrix.Translation(Vector(move.get("slide_mm", (0, 0, 0))) / 1000)
        if "turn" in move:
            axis, degrees = move["turn"]
            change = change @ pivot @ Matrix.Rotation(math.radians(degrees), 4, Vector(axis)) @ pivot.inverted()
        ob.matrix_world = change @ ob.matrix_world

    def back():
        for thing, render, viewport in was:
            thing.hide_render, thing.hide_viewport = render, viewport
        for ob, basis in moved:
            ob.matrix_basis = basis
        bpy.context.view_layer.update()
    return back


def sheet(paths, out, columns=3, width=640):
    """One page of all the pictures, in their own colours."""
    tiles = []
    for path in paths:
        im = bpy.data.images.load(str(path))
        im.colorspace_settings.name = "Non-Color"
        im.scale(width, round(im.size[1] * width / im.size[0]))
        tiles.append(np.array(im.pixels[:], np.float32).reshape(im.size[1], width, im.channels)[..., :3])
    tiles += [np.ones_like(tiles[0])] * (-len(tiles) % columns)
    rows = [np.concatenate(tiles[n:n + columns], 1) for n in range(0, len(tiles), columns)]
    page = np.concatenate(rows[::-1], 0)
    im = bpy.data.images.new("sheet", page.shape[1], page.shape[0])
    im.colorspace_settings.name = "Non-Color"
    im.pixels = np.concatenate([page, np.ones(page.shape[:2] + (1,), np.float32)], 2).ravel()
    im.filepath_raw, im.file_format = str(out), "JPEG"
    im.save()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    name = re.fullmatch(r"pictures_([a-z0-9_]+)\.json", pathlib.Path(argv[0]).name) if argv else None
    if not name:
        sys.exit(__doc__)
    spec, draft = json.loads(pathlib.Path(argv[0]).read_text()), "--draft" in argv
    root = pathlib.Path(argv[argv.index("--out") + 1]) if "--out" in argv else ROOT / "out" / "proofs"
    out = root.resolve() / name[1]
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.jpg"):
        old.unlink()

    studio.setup(SCENE, samples=16 if draft else 48)
    SCENE.view_settings.exposure = 0.9
    SCENE.render.image_settings.file_format, SCENE.render.image_settings.quality = "JPEG", 88
    base, taken = visible(), []
    if not base:
        sys.exit("proof: nothing is visible in this master")

    def picture(file, direction, objects, zoom=1.0):
        taken.append(out / f"{file}.jpg")
        shoot(taken[-1], direction, objects, zoom, draft)

    options = {c.name: [o for o in c.all_objects if o.type == "MESH"] for c in bpy.data.collections if c.hide_render}
    options = {n: obs for n, obs in sorted(options.items()) if obs}
    measured = {"size_mm": size(base), "triangles": triangles(base), "objects": len(base),
                "options": {n: triangles(obs) for n, obs in options.items()}, "states": {}}
    for view, direction in VIEWS.items():
        picture(view, direction, base)
    shown = set()
    for state in spec.get("states", []):
        back = pose(state)
        objects = visible()
        shown |= set(state.get("show", []))
        measured["states"][state["name"]] = {**size(objects), "triangles": triangles(objects)}
        picture("state_" + state["name"], state.get("dir", HERO), objects, state.get("zoom", 1.0))
        back()
    for close in spec.get("closeups", []):
        back = pose(close)
        picture("close_" + close["name"], close.get("dir", HERO), [named(n) for n in close["objects"]],
                close.get("zoom", 1.0))
        back()
    measured["options_without_a_picture"] = sorted(set(options) - shown)
    (out / "measured.json").write_text(json.dumps(measured, indent=1) + "\n")
    sheet(taken, out / "sheet.jpg")
    print("proof:", len(taken), "pictures in", out)
    print("proof:", json.dumps(measured))


if __name__ == "__main__":
    main()
