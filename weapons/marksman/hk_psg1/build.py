import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

from weapon_kit import build as kit
from weapon_kit import live, scene, studio

from magazines import g3_20
from magazines import shading as magazine_shading
from psg1 import (barrel, frame, lower, markings, receiver, review, scope, shading,
                  stock, texsets)

BLOCKOUT = live.out(frame.WEAPON, "blockout", "psg1_blockout.blend")
MASTER = os.path.join(REPO, "out", "masters", "psg1_master.blend")
PARTS = (receiver, barrel, lower, stock, scope)
REVIEW = review.REVIEW


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    g3_20.place(g3_20.COLLECTION, frame.MAG_CATCH, frame.MAG_TILT, mat("MagSteel"), mat("Brass"),
                mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    bpy.context.view_layer.update()


def _marked(face):
    c = face.calc_center_median()
    return (face.normal.x > 0.9 and c.x > shading.SKIN_X and frame.Z(170) < c.z < frame.Z(100)
            and frame.Y(560) < c.y < frame.Y(360))


MARKINGS_BOOST = 1.6


def texture():
    boosts = {n: (_marked, MARKINGS_BOOST) for n in ("PSG1_Receiver", "PSG1_TriggerHousing")}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names(), markings.names())


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(600), frame.Z(120)), (-0.85, -0.75, 0.42), 50),
    "studio_three_quarter_left": ((0.0, frame.Y(600), frame.Z(120)), (0.85, 0.75, 0.38), 50),
    "studio_receiver": ((0.0, frame.Y(420), frame.Z(110)), (-0.30, -0.18, 0.14), 50),
    "studio_grip": ((0.0, frame.Y(330), frame.Z(190)), (0.26, 0.05, 0.02), 50),
    "studio_scope": ((0.0, frame.Y(420), frame.Z(40)), (-0.30, -0.22, 0.16), 50),
    "studio_markings": ((frame.RECEIVER_LOWER_HALF, frame.Y(470), frame.Z(118)),
                        (0.20, 0.01, 0.05), 50),
}


def run_studio(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio.setup(sc)
    for name, (target, offset, lens) in STUDIO.items():
        studio.look(sc, os.path.join(out, name + ".png"), target, offset, lens=lens)
    studio.cleanup(sc)


def meshes():
    return [ob for col in frame.COLLECTIONS if col != scene.CUTTERS
            for ob in bpy.data.collections[col].objects if ob.type == "MESH"]


def measure():
    lo, hi = kit.bounds(("Base", "Scope", "Mag_20"))
    blo, bhi = kit.bounds_of([bpy.data.objects["PSG1_Barrel"]])
    tris = kit.all_tris(meshes())
    _, scope_hi = kit.bounds(("Scope",))
    mag_lo, _ = kit.bounds(("Mag_20",))
    mm = lambda v: round(v * 1000, 1)
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_from_bolt_face_mm": mm(bhi.y - blo.y),
        "scope_top_to_mag_floor_mm": mm(scope_hi.z - mag_lo.z),
        "muzzle_y_mm": mm(lo.y),
        "butt_y_mm": mm(hi.y),
        "published": {"overall_mm": 1230, "barrel_mm": 650, "width_mm": 59,
                      "height_with_scope_mm": 258},
        "tris": tris,
        "tris_total": sum(tris.values()),
    }


def run_review(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    side = os.path.join(out, REVIEW.side_name + ".png")
    REVIEW.side(sc, side)
    report = {"measured": measure(),
              "vs_reference": REVIEW.compare(side, os.path.join(out, "right_vs_reference.png"))}
    long_side = os.path.join(out, "right_long_mag.png")
    review.LONG_MAG.side(sc, long_side)
    report["vs_long_mag_picture"] = review.LONG_MAG.compare(
        long_side, os.path.join(out, "right_vs_long_mag_picture.png"))
    REVIEW.beside(sc, out)
    REVIEW.views(sc, out)
    REVIEW.joins(sc, out)
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


def _remove_collection(name):
    col = bpy.data.collections.get(name)
    if col is not None:
        for ob in list(col.objects):
            bpy.data.objects.remove(ob)
        bpy.data.collections.remove(col)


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
    sc = bpy.context.scene
    if "--live" in argv:
        path = live.publish(frame.WEAPON, _arg(argv, "--live"),
                            lambda folder: REVIEW.shots(sc, folder), REVIEW.cleanup)
        print("live preview", path)
    REVIEW.cleanup()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
