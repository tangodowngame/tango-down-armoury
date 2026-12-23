import json
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"),
                 os.path.join(REPO, "weapons", "attachments")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene, studio

from attachments import shading as attachment_shading
from magazines import g3_20
from magazines import shading as magazine_shading
from g3 import (barrel, frame, furniture, lower, markings, receiver, review, shading, sights,
                suppressor, texsets)

BLOCKOUT = live.out(frame.WEAPON, "blockout", "g3_blockout.blend")
MASTER = outdir.master("g3_master.blend")
PARTS = (receiver, barrel, sights, lower, furniture, suppressor)
OPTIONS = (frame.SUPPRESSOR,)
REVIEW = review.REVIEW


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    g3_20.place(g3_20.COLLECTION, frame.MAG_CATCH, frame.MAG_TILT, mat("MagSteel"), mat("Brass"),
                mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    show_options()
    bpy.context.view_layer.update()


def show_options(*names):
    for col in OPTIONS:
        kit.show([col], col in names)


def texture():
    boosts = {n: (markings.on_markings, markings.BOOST)
              for n in ("G3A3_Receiver", "G3A3_TriggerHousing")}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names()
                       + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def meshes():
    return [ob for col in frame.COLLECTIONS if col not in (scene.CUTTERS, *OPTIONS)
            for ob in bpy.data.collections[col].objects if ob.type == "MESH"]


def evaluated_bounds(obs):
    dg = bpy.context.evaluated_depsgraph_get()
    corners = [ob.matrix_world @ Vector(c) for ob in obs for c in ob.evaluated_get(dg).bound_box]
    return Vector(map(min, *corners)), Vector(map(max, *corners))


def measure():
    lo, hi = evaluated_bounds(meshes())
    blo, bhi = kit.bounds_of([bpy.data.objects["G3A3_Barrel"]])
    hlo, hhi = kit.bounds_of([bpy.data.objects["G3A3_FlashHider"]])
    tris = kit.all_tris(meshes())
    mm = lambda v: round(v * 1000, 1)
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y),
        "hider_diameter_mm": mm(hhi.x - hlo.x),
        "hider_length_mm": mm(hhi.y - hlo.y),
        "sight_radius_mm": mm(sights.APERTURE_Y - frame.FRONT_POST_Y),
        "muzzle_y_mm": mm(lo.y),
        "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 1025, "barrel_mm": 450, "sight_radius_mm": 572,
                      "height_mm": 220, "width_mm": 45, "hider_diameter_mm": 22},
        "tris": tris,
        "tris_total": sum(tris.values()),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(1000), frame.Z(170)), (0.85, -0.75, 0.40), 50),
    "studio_three_quarter_right": ((0.0, frame.Y(1000), frame.Z(170)), (-0.85, -0.75, 0.40), 50),
    "studio_receiver": ((0.0, frame.Y(1230), frame.Z(150)), (0.32, -0.14, 0.12), 50),
    "studio_receiver_right": ((0.0, frame.Y(1180), frame.Z(140)), (-0.32, -0.14, 0.12), 50),
    "studio_grip": ((0.0, frame.Y(1330), frame.Z(260)), (0.26, -0.08, 0.02), 50),
    "studio_muzzle": ((0.0, frame.Y(170), frame.Z(110)), (0.17, -0.20, 0.07), 50),
    "studio_stock": ((0.0, frame.Y(1800), frame.Z(200)), (0.30, 0.26, 0.10), 50),
    "studio_markings": ((frame.WELL_HALF, frame.Y(1180), frame.Z(195)), (0.20, 0.0, 0.03), 50),
}


def run_studio(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio.setup(sc)
    for name, (target, offset, lens) in STUDIO.items():
        studio.look(sc, os.path.join(out, name + ".png"), target, offset, lens=lens)
    studio.cleanup(sc)


def run_review(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    side = os.path.join(out, REVIEW.side_name + ".png")
    REVIEW.side(sc, side)
    report = {"measured": measure(),
              "vs_reference": REVIEW.compare(side, os.path.join(out, "left_vs_reference.png"))}
    REVIEW.beside(sc, out)
    REVIEW.views(sc, out)
    REVIEW.joins(sc, out)
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    bake = "--bake" in argv
    out = _arg(argv, "--out", MASTER if bake else BLOCKOUT)
    build()
    texel = texture() if bake else None
    if texel:
        print("TEXEL", json.dumps(texel))
    if "--measure" in argv:
        print(json.dumps(measure(), indent=2))
    if "--review" in argv:
        run_review(_arg(argv, "--review"))
    if "--studio" in argv:
        run_studio(_arg(argv, "--studio"))
    REVIEW.cleanup()
    if "--options" in argv:
        show_options(*OPTIONS)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
