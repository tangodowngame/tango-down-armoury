import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

from weapon_kit import build as kit
from weapon_kit import live, scene

from vz61 import (frame, grip, inferred, lower, magazine, receiver, shading, stock,
                  studio, texsets)
from vz61.review import REVIEW

GUN = ("Base", "Stock", "Mag_20")

MODULES = {
    "receiver": ("VZ61_Receiver", "VZ61_Nose", "VZ61_RearEnd"),
    "barrel": ("VZ61_Barrel",),
    "sights": ("VZ61_FrontSight", "VZ61_RearSight"),
    "bolt": ("VZ61_Bolt",),
    "lower": ("VZ61_Lower", "VZ61_Fittings", "VZ61_TriggerGuard", "VZ61_Trigger", "VZ61_Selector"),
    "grip": ("VZ61_Grip",),
    "stock": ("VZ61_Stock",),
    "magazine": ("VZ61_Mag20",),
}


MASTER = os.path.join(REPO, "out", "masters", "vz61_master.blend")


def sane(reach=0.6):
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.name.startswith(scene.CUT_PREFIX):
            continue
        ev = ob.evaluated_get(dg)
        far = max((abs(c) for v in ev.data.vertices for c in (ob.matrix_world @ v.co)),
                  default=0.0)
        assert far < reach, "%s's evaluated mesh reaches %.3g m: rebuild" % (ob.name, far)


def build(textured=False, rebake=False):
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    for module in (receiver, lower, grip, magazine, stock):
        module.build()
    shading.set_properties()
    bpy.context.view_layer.update()
    sane()
    if not (textured or rebake):
        return None
    texel = kit.texture(texsets.TEXSETS, None, rebake, None, shading.names(), ())
    bpy.context.view_layer.update()
    return texel


def measure():
    mm = lambda v: round(v * 1000, 1)
    m = {}
    stock.set_position("folded")
    lo, hi = kit.bounds(GUN)
    m["overall_folded_mm"] = mm(hi.y - lo.y)
    m["height_folded_mm"] = mm(hi.z - lo.z)
    m["width_mm"] = mm(hi.x - lo.x)
    m["stock_open_degrees"] = stock.open_angle()
    stock.set_position("open")
    lo2, hi2 = kit.bounds(GUN)
    m["overall_open_mm"] = mm(hi2.y - lo2.y)
    m["height_open_mm"] = mm(hi2.z - lo2.z)
    stock.set_position("folded")
    b_lo, b_hi = kit.bounds_of([bpy.data.objects["VZ61_Barrel"]])
    m["muzzle_ahead_of_nose_mm"] = mm(frame.Y(200) - b_lo.y)
    m["barrel_from_muzzle_to_chamber_mm"] = mm(frame.CHAMBER_Y - frame.MUZZLE_Y)
    m["sight_radius_mm"] = mm(frame.REAR_SIGHT_Y - frame.FRONT_POST_Y)
    m["bolt_stroke_mm"] = mm(receiver.BOLT_STROKE)
    m["mm_per_px"] = round(frame.MM_PER_PX, 4)
    meshes = [ob for ob in bpy.data.objects if ob.type == "MESH"
              and not ob.name.startswith(scene.CUT_PREFIX)]
    counts = kit.all_tris(meshes)
    m["tris_per_object"] = counts
    m["tris_per_module"] = {k: sum(counts.get(n, 0) for n in names)
                            for k, names in MODULES.items()}
    m["tris_gun_with_magazine"] = sum(counts.values())
    m["unassigned_objects"] = [n for n in counts
                               if not any(n in v for v in MODULES.values())]
    return m


def swing():
    others = [ob for ob in bpy.data.objects if ob.type == "MESH" and ob.visible_get()
              and ob.name != "VZ61_Stock" and not ob.name.startswith(scene.CUT_PREFIX)]
    away = [ob for ob in others if ob.name != "VZ61_RearEnd"]
    every = stock.clearance(others)
    clear = stock.clearance(away)
    return {"overlapping_at_degrees": {str(d): hits for d, hits, _ in every if hits},
            "overlapping_away_from_hinge_at_degrees": [d for d, hits, _ in clear if hits],
            "nearest_mm_away_from_hinge": round(min(n for _, _, n in clear) * 1000, 2),
            "nearest_mm_by_degree": {str(d): round(n * 1000, 2) for d, _, n in clear}}


def swing_shots(out):
    from weapon_kit import review as kr
    from mathutils import Vector
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    kr._setup(sc, transparent=False)
    end = stock.open_angle()
    hy, hz = frame.HINGE
    centre = Vector((0.0, hy - 0.12, hz - 0.02))
    for k, f in enumerate((0.0, 0.15, 0.3, 0.45, 0.6, 0.8, 1.0)):
        stock.set_position("folded", end * f)
        kr.camera(sc, centre + Vector((1.0, 0, 0)), centre, ortho=0.62)
        kr.render(sc, os.path.join(out, "side_%d.png" % k), 1240, 860)
    butt = Vector((0.0, frame.Y(100), frame.Z(230)))
    for k, deg in enumerate((0.0, -3.0, -6.0, -10.0)):
        stock.set_position("folded", deg)
        kr.camera(sc, butt + Vector((0.10, -0.16, 0.09)), butt, lens=45)
        kr.render(sc, os.path.join(out, "lift_%d.png" % k), 900, 900)
    stock.set_position("folded")


def run_review(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    m = measure()
    stock.set_position("folded")
    path = REVIEW.side(sc, os.path.join(out, "left.png"))
    m["silhouette"] = REVIEW.compare(path, os.path.join(out, "left_vs_cc0.png"))
    REVIEW.beside(sc, out)
    REVIEW.views(sc, out)
    REVIEW.joins(sc, out)
    stock.set_position("open")
    REVIEW.side(sc, os.path.join(out, "left_stock_open.png"), whole=True)
    open_dir = os.path.join(out, "stock_open")
    os.makedirs(open_dir, exist_ok=True)
    REVIEW.views(sc, open_dir)
    stock.set_position("folded")
    m["stock_swing"] = swing()
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(m, f, indent=2)
    with open(os.path.join(out, "INFERRED.md"), "w") as f:
        f.write(inferred.markdown())
    print("VZ61 REVIEW", json.dumps({k: v for k, v in m.items() if k != "tris_per_object"},
                                    indent=1))


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    texel = build(textured="--textured" in argv or "--bake" in argv, rebake="--bake" in argv)
    if texel:
        print("VZ61 TEXEL", json.dumps(texel))
    m = measure()
    m.pop("tris_per_object")
    print("VZ61 BUILD", json.dumps(m, indent=1))
    sc = bpy.context.scene
    if "--review" in argv:
        run_review(_arg(argv, "--review"))
        REVIEW.cleanup()
    if "--swing" in argv:
        swing_shots(_arg(argv, "--swing"))
        REVIEW.cleanup()
    if "--studio" in argv:
        studio.run(_arg(argv, "--studio"))
    if "--live" in argv:
        def shots(d):
            REVIEW.shots(sc, d)
            stock.set_position("open")
            REVIEW.side(sc, os.path.join(d, "left_stock_open.png"), whole=True)
            stock.set_position("folded")

        live.publish(frame.WEAPON, _arg(argv, "--live"), shots, REVIEW.cleanup)
    stock.set_position(_arg(argv, "--stock", "folded"))
    if "--out" in argv:
        live.save(_arg(argv, "--out"))
    if "--bake" in argv:
        live.save(MASTER)


main()
