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

from makarov import (barrel, frame, grip, magazine, receiver, shading, slide,
                     studio, texsets, trigger_group)
from makarov.review import REVIEW

MASTER = os.path.join(REPO, "out", "masters", "makarov_master.blend")

MODULES = {
    "slide": ("MAK_Slide", "MAK_RearSight"),
    "frame": ("MAK_Frame", "MAK_TriggerGuard"),
    "grip": ("MAK_Grip",),
    "controls": ("MAK_Trigger", "MAK_Hammer", "MAK_Safety", "MAK_SlideStop", "MAK_MagCatch",
                 "MAK_Lanyard"),
    "barrel": ("MAK_Barrel",),
    "magazine": ("MAK_Magazine",),
}


def build(textured=True, rebake=False):
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    slide.build()
    receiver.build()
    grip.build()
    trigger_group.build()
    barrel.build()
    magazine.build()
    shading.set_properties()
    bpy.context.view_layer.update()
    if not textured:
        return None
    return kit.texture(texsets.TEXSETS, None, rebake, None, shading.names(),
                       (shading.FIELD_NAME,))


def measure():
    m = {}
    lo, hi = kit.bounds(["Base", "Mag_8"])
    mm = lambda v: round(v * 1000, 1)
    m["overall_mm"] = mm(hi.y - lo.y)
    m["height_mm"] = mm(hi.z - lo.z)
    m["width_mm"] = mm(hi.x - lo.x)
    m["muzzle_y_mm"], m["rear_y_mm"] = mm(lo.y), mm(hi.y)
    blo, bhi = kit.bounds_of([bpy.data.objects["MAK_Barrel"]])
    m["barrel_mm"] = mm(bhi.y - blo.y)
    slo, shi = kit.bounds_of([bpy.data.objects["MAK_Slide"]])
    m["slide_length_mm"], m["slide_width_mm"] = mm(shi.y - slo.y), mm(shi.x - slo.x)
    glo, ghi = kit.bounds_of([bpy.data.objects["MAK_Grip"]])
    m["grip_width_mm"] = mm(ghi.x - glo.x)
    meshes = [ob for ob in bpy.data.objects if ob.type == "MESH"
              and not ob.name.startswith(scene.CUT_PREFIX)]
    counts = kit.all_tris(meshes)
    m["tris_per_object"] = counts
    m["tris_per_module"] = {k: sum(counts.get(n, 0) for n in names)
                            for k, names in MODULES.items()}
    m["tris_total"] = sum(counts.values())
    m["unassigned_objects"] = [n for n in counts if not any(n in v for v in MODULES.values())]
    m["mm_per_px"] = round(frame.MM_PER_PX, 4)
    m["inferred"] = frame.INFERRED
    return m


def run_review(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    m = measure()
    path = REVIEW.side(sc, os.path.join(out, "right.png"))
    m["silhouette"] = REVIEW.compare(path, os.path.join(out, "right_vs_imfdb.png"))
    REVIEW.beside(sc, out)
    REVIEW.views(sc, out)
    REVIEW.joins(sc, out)
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(m, f, indent=2)
    print("MAKAROV REVIEW", json.dumps({k: v for k, v in m.items()
                                        if k not in ("tris_per_object", "inferred")}, indent=1))


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = _arg(argv, "--out", MASTER)
    texel = build(textured="--blockout" not in argv, rebake="--bake" in argv)
    print("MAKAROV TEXEL", json.dumps(texel))
    m = measure()
    m.pop("tris_per_object")
    print("MAKAROV BUILD", json.dumps(m, indent=1))
    sc = bpy.context.scene
    if "--shots" in argv:
        REVIEW.shots(sc, _arg(argv, "--shots"))
        REVIEW.cleanup()
    if "--review" in argv:
        run_review(_arg(argv, "--review"))
        REVIEW.cleanup()
    if "--studio" in argv:
        studio.run(_arg(argv, "--studio"))
    if "--live" in argv:
        live.publish(frame.WEAPON, _arg(argv, "--live"), lambda d: REVIEW.shots(sc, d),
                     REVIEW.cleanup)
    if "--out" in argv or "--live" not in argv:
        live.save(out)


main()
