"""Run the mesh QA on every state a model can be put in, not only the one it opens in.

  blender -b MASTER.blend --factory-startup --python-exit-code 1 --python tools/check_states.py -- weapons/launchers/rpg_7/pictures_rpg_7.json

The states are those of the picture list `tools/proof.py` uses. Options can replace one another, so a stock
that passes folded away may still cut into a sight nobody showed with it. Also lists objects no state shows,
objects without UVs or a material, unapplied scale and missing images. Ends with an error if anything fails.

A state's "move" is not applied: parts are checked where they rest, and a state that only moves something is skipped.
Clearance through a part's travel is a separate check.
"""
import contextlib
import io
import json
import os
import pathlib
import runpy
import sys

import bpy

ROOT = pathlib.Path(__file__).resolve().parents[1]
QA = ROOT / "skills/qa/blender-asset-qa/scripts/qa_check.py"
MESHES = [ob for ob in bpy.data.objects if ob.type == "MESH"]


def shown():
    bpy.context.view_layer.update()
    return [ob.name for ob in bpy.context.scene.objects
            if ob.type == "MESH" and ob.visible_get() and not ob.hide_render
            and not any(c.hide_render for c in ob.users_collection)]


def qa(names):
    sys.argv = [str(QA), "--", "--objects", *names, "--profile", "game"]
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.suppress(SystemExit):
        runpy.run_path(str(QA), run_name="__main__")
    parts = out.getvalue().split("@@JSON@@")
    if len(parts) < 2:
        return {"pass": False, "errors": ["no answer from qa_check: " + parts[0][-300:]], "warnings": []}
    answer = json.loads(parts[1])
    return answer.get("result", answer)


def put(state):
    for key, hidden in (("hide", True), ("show", False)):
        for name in state.get(key, []):
            item = bpy.data.collections.get(name) or bpy.data.objects[name]
            item.hide_render = item.hide_viewport = hidden


def problems(seen):
    missing = [im.name for im in bpy.data.images if im.source == "FILE" and not im.packed_file
               and not os.path.exists(bpy.path.abspath(im.filepath))]
    found = {
        "in no state": [ob.name for ob in MESHES if ob.name not in seen],
        "no UVs": [ob.name for ob in MESHES if not ob.data.uv_layers],
        "no material": [ob.name for ob in MESHES if not any(s.material for s in ob.material_slots)],
        "unapplied scale": [ob.name for ob in MESHES if any(abs(s - 1) > 1e-4 for s in ob.scale)],
        "missing images": missing,
    }
    return {what: names for what, names in found.items() if names}


def main():
    states = [{"name": "default"}]
    if "--" in sys.argv:
        listed = json.loads(pathlib.Path(sys.argv[sys.argv.index("--") + 1]).read_text()).get("states", [])
        states += [state for state in listed if state.get("show") or state.get("hide")]
    items = [*bpy.data.collections, *MESHES]
    seen, failed = set(), False
    for state in states:
        before = [(item, item.hide_render, item.hide_viewport) for item in items]
        put(state)
        names = shown()
        seen.update(names)
        answer = qa(names)
        failed |= not answer.get("pass")
        print("STATE %-28s %s, %d meshes, %d warnings" % (state["name"], "pass" if answer.get("pass") else "FAIL",
                                                          len(names), len(answer.get("warnings") or [])))
        for error in answer.get("errors") or []:
            print("  ", error)
        for item, render, viewport in before:
            item.hide_render, item.hide_viewport = render, viewport
    for what, names in problems(seen).items():
        failed = True
        print("ALSO  %s: %s" % (what, ", ".join(names)))
    if failed:
        raise SystemExit("check_states: something failed")
    print("check_states: all %d states pass" % len(states))


main()
