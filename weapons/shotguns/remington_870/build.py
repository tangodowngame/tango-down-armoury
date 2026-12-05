import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

from remington_870 import (barrel, frame, furniture, receiver, review, shading,
                           studio, texsets)
from weapon_kit import build as kit
from weapon_kit import live, scene

PREVIEW = live.out(frame.WEAPON, "live", "master_preview.blend")
PARTS = (receiver, barrel, furniture)


def build(textured=False, rebake=False):
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    for module in PARTS:
        module.build()
    shading.set_properties()
    bpy.context.view_layer.update()
    if textured:
        return kit.texture(texsets.TEXSETS, None, rebake, None, shading.names(),
                           shading.images())
    return None


def meshes():
    return [ob for col in frame.COLLECTIONS if col != scene.CUTTERS
            for ob in bpy.data.collections[col].objects if ob.type == "MESH"]


def measure():
    mm = lambda v: round(v * 1000, 1)
    lo, hi = kit.bounds(("Base",))
    rlo, rhi = kit.bounds_of([bpy.data.objects["R870_Receiver"]])
    flo, fhi = kit.bounds_of([bpy.data.objects["R870_Forend"]])
    tris = kit.all_tris(meshes())
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "receiver_mm": {"length": mm(rhi.y - rlo.y), "height": mm(rhi.z - rlo.z),
                        "width": mm(rhi.x - rlo.x)},
        "forend_mm": {"length": mm(fhi.y - flo.y), "height": mm(fhi.z - flo.z),
                      "width": mm(fhi.x - flo.x)},
        "barrel_mm": mm(frame.BARREL),
        "muzzle_y_mm": mm(lo.y), "butt_y_mm": mm(hi.y),
        "top_z_mm": mm(hi.z), "bottom_z_mm": mm(lo.z),
        "tris": tris, "tris_total": sum(tris.values()),
    }


def main(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    out = args[args.index("--out") + 1] if "--out" in args else None
    if out and "--bake" not in args:
        raise SystemExit("--out writes the master, which only a baking build may: add --bake")
    texel = build(textured="--texture" in args or "--bake" in args, rebake="--bake" in args)
    report = {"measured": measure(), "texel_px_per_m": texel}
    folder = None
    if "--review" in args:
        folder = args[args.index("--review") + 1]
    if "--live" in args:
        folder = live.out(frame.WEAPON, "iter-" + args[args.index("--live") + 1])
    if folder:
        report["right_vs_reference"] = review.run(folder)
        with open(os.path.join(folder, "measurements.json"), "w") as f:
            json.dump(report, f, indent=2)
    if "--studio" in args:
        studio.run(args[args.index("--studio") + 1])
    elif folder and texel:
        studio.run(folder)
    print(json.dumps(report, indent=2))
    review.cleanup()
    if out:
        live.save(out)
        print("wrote", out, os.path.getsize(out), "bytes")
    live.save(PREVIEW, absolute=True)
    print("wrote", PREVIEW, os.path.getsize(PREVIEW), "bytes")


if __name__ == "__main__":
    main(sys.argv)
