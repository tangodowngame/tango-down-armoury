import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, os.path.join(REPO, "lib")]

from attachments import cco, foregrip, pso1, scope, shading, texture
from attachments.cans import PistolCan, RifleCan
from attachments.day_scope import DAY56
from attachments.scope_3x9 import SCOPE as SCOPE3X9
from attachments.scope_10x import SCOPE as SCOPE10X
from attachments import m203, round40x46
from weapon_kit import bake, scene, studio, uv
from weapon_kit import build as kit
from weapon_kit.texsets import TextureSets

ATTACHMENTS = {
    "CCO": lambda at: cco.place("CCO", "ATT", at),
    "RifleCan": lambda at: RifleCan.place("RifleCan", "ATT", at, 0.0),
    "PistolCan": lambda at: PistolCan.place("PistolCan", "ATT", at, 0.0042),
    "Scope4x24": lambda at: scope.place("Scope4x24", "ATT", at),
    "Foregrip": lambda at: foregrip.place("Foregrip", "ATT", at),
    # a row lower than its turn, clear of the foregrip
    "PSO1": lambda at: pso1.place("PSO1", "ATT", (at[0] + pso1.AXIS_IN, at[1] - pso1.FRONT,
                                                  at[2] - pso1.AXIS_UP - SPACING)),
    "DayScope56": lambda at: DAY56.place("DayScope56", "ATT", (at[0], at[1] + 0.234, at[2] - 0.20)),
}
ATTACHMENTS["Scope3x9"] = lambda at: SCOPE3X9.place("Scope3x9", "ATT", (at[0], at[1] + 0.20, at[2] - 0.20))
ATTACHMENTS["Scope10x"] = lambda at: SCOPE10X.place("Scope10x", "ATT", (at[0], at[1] + 0.20, at[2] - 0.20))


def _m203(at):
    m203.place("M203", "ATT", (at[0], at[1] + 0.20, at[2] - 0.32))
    m203.place_sight("M203", "ATT", (at[0], at[1] + 0.18, at[2] - 0.21))
    # the long barrel lies below the launcher, which wears the short one
    bpy.data.objects["ATT_M203Barrel12"].location.z -= 0.07


ATTACHMENTS["M203"] = _m203
ATTACHMENTS["Round40x46"] = lambda at: round40x46.place("Round40x46", "ATT", (at[0], at[1] + 0.40, at[2] - 0.20))
SPACING = 0.12
CEILING = 3277


def textures():
    sets = {name: texture.SHIPPED.objects(name, "ATT") for name in ATTACHMENTS}
    return TextureSets(texture.PREFIX, texture.FOLDER, sets)


def meshes():
    return [ob for ob in bpy.data.objects
            if ob.type == "MESH" and not ob.name.startswith(scene.CUT_PREFIX)]


def build():
    scene.reset("attachments", list(ATTACHMENTS) + [scene.CUTTERS], shading.sources)
    for i, place in enumerate(ATTACHMENTS.values()):
        place((0.0, 0.0, -SPACING * i))
    shading.set_properties()
    bpy.context.view_layer.update()


def run(names):
    """Bake the named sets; load the others."""
    ts = textures()
    build()
    print("ATTACHMENT TRIS", json.dumps(kit.all_tris(meshes())))
    state = uv.shown_all()
    uv.apply_stacks(meshes())
    sets = {name: [bpy.data.objects[n] for n in ts.sets[name]] for name in ts.sets}
    texel = {}
    for name, obs in sets.items():
        if name not in names:
            texture.SHIPPED.loader(name)(obs)
            continue
        texel.update(uv.unwrap_sets({name: obs}, ceiling=CEILING))
        bake.bake_all(ts, {name: obs})
        texture.SHIPPED.save_uvs(name, obs)
    bake.apply_materials(ts, sets, shading.names(), shading.images())
    uv.put_back(state)
    bpy.context.view_layer.update()
    print("ATTACHMENTS TEXEL", json.dumps(texel))


SHOTS = {
    "cco": ((0.0, 0.055, 0.0), (0.22, -0.24, 0.13)),
    "rifle_can_front": ((0.0, -0.10, -SPACING), (0.26, -0.30, 0.12)),
    "rifle_can_rear": ((0.0, -0.09, -SPACING), (-0.24, 0.30, 0.12)),
    "pistol_can_front": ((0.0, -0.085, -2 * SPACING), (0.24, -0.27, 0.11)),
    "pistol_can_rear": ((0.0, -0.075, -2 * SPACING), (0.22, 0.27, 0.11)),
    "foregrip": ((0.0, 0.0, -4 * SPACING - 0.05), (0.22, -0.27, 0.11)),
    "pso1": ((0.0, 0.14, -6 * SPACING - 0.03), (0.34, -0.36, 0.17)),
    "pso1_right": ((0.0, 0.14, -6 * SPACING - 0.03), (-0.34, 0.36, 0.17)),
    "day_scope": ((0.0, 0.21, -6 * SPACING - 0.17), (-0.62, -0.50, 0.26)),
    "day_scope_rear": ((0.0, 0.25, -6 * SPACING - 0.17), (0.40, 0.62, 0.24)),
    "scope": ((0.0, 0.11, -3 * SPACING), (0.26, -0.30, 0.15)),
    "scope_rear": ((0.0, 0.11, -3 * SPACING), (-0.26, 0.30, 0.13)),
}
SHOTS["scope_3x9"] = ((0.0, 0.19, -7 * SPACING - 0.19), (-0.46, -0.40, 0.20))
SHOTS["scope_3x9_rear"] = ((0.0, 0.21, -7 * SPACING - 0.19), (0.32, 0.46, 0.20))
SHOTS["scope_10x"] = ((0.0, 0.19, -8 * SPACING - 0.18), (-0.46, -0.40, 0.20))
SHOTS["scope_10x_rear"] = ((0.0, 0.21, -8 * SPACING - 0.18), (0.32, 0.46, 0.20))

SHOTS["m203"] = ((0.0, 0.12, -9 * SPACING - 0.32), (0.44, -0.40, 0.20))
SHOTS["m203_right"] = ((0.0, 0.12, -9 * SPACING - 0.32), (-0.44, 0.40, 0.16))
SHOTS["round_40x46"] = ((0.0, 0.35, -10 * SPACING - 0.20), (0.16, -0.14, 0.07))


def shots(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio.setup(sc, samples=48)
    for name, (target, offset) in SHOTS.items():
        studio.look(sc, os.path.join(out, name + ".png"), target, offset, w=1200, h=750)
    studio.cleanup(sc)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def arg(name):
        return argv[argv.index(name) + 1] if name in argv else None
    values = {arg("--preview"), arg("--shots")}
    unknown = [a for a in argv if not a.startswith("--") and a not in values
               and a not in ATTACHMENTS]
    if unknown:
        raise SystemExit("attachments: no set %s (sets: %s)" % (unknown, ", ".join(ATTACHMENTS)))
    if "--draft" in argv:
        build()
        print("ATTACHMENT TRIS", json.dumps(kit.all_tris(meshes())))
    else:
        named = list(ATTACHMENTS) if "--all" in argv else [a for a in argv if a in ATTACHMENTS]
        if not named and not any(values):
            raise SystemExit("attachments: name the sets to bake, or --all to bake every one over "
                             "its tracked textures (sets: %s)" % ", ".join(ATTACHMENTS))
        run(named)
    if "--shots" in argv:
        shots(arg("--shots"))
    if "--preview" in argv:
        os.makedirs(os.path.dirname(arg("--preview")), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=arg("--preview"), compress=True, copy=True)


main()
