import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"),
                 os.path.join(REPO, "weapons", "attachments")]

import outdir
from attachments import shading as attachment_shading
from magazines import aug30
from magazines import shading as magazine_shading
from weapon_kit import build as kit
from weapon_kit import live, scene

from aug import (barrel, fitted, frame, hidden, housing, moving, receiver, shading, studio,
                 suppressor, texsets)
from aug.frame import R
from aug.review import REVIEW

MASTER = outdir.master("aug_master.blend")

MODULES = {
    "housing, guard and grip (CC0)": ("AUG_Housing",),
    "sling loop, pins and button": ("AUG_SlingLoop", "AUG_Pins", "AUG_Button"),
    "receiver and scope (CC0)": ("AUG_Receiver",),
    "scope caps and lenses (CC0)": ("AUG_Scope",),
    "barrel": ("AUG_Barrel", "AUG_GasBlock"),
    "foregrip (CC0)": ("AUG_Foregrip",),
    "moving parts": ("AUG_ChargingHandle", "AUG_Trigger", "AUG_Safety", "AUG_MagRelease",
                     "AUG_BoltCarrier"),
    "magazine": ("AUG30_Body", "AUG30_Plate", "AUG30_Rounds"),
    "suppressor": ("AUG_RifleCan",),
}
OPTIONS = {"Suppressor": "suppressor"}


def build(rebake=False, keep_hidden=False):
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    housing.build()
    receiver.build()
    barrel.build()
    moving.build()
    suppressor.build()
    top = R(*aug30.TOP)
    aug30.place((0.0, *top))
    magazine_shading.set_properties()
    bpy.context.view_layer.update()
    if not keep_hidden:
        print("AUG HIDDEN", json.dumps(hidden.remove()))
    texel = kit.texture(texsets.TEXSETS, None, rebake, None,
                        shading.names() + magazine_shading.names()
                        + attachment_shading.names(), attachment_shading.images())
    show_options()
    return texel


def show_options(*names):
    for col in OPTIONS:
        kit.show([col], col in names)


def measure():
    m = {}
    lo, hi = kit.bounds(["Base", "Mag_AUG30"])
    mm = lambda v: round(v * 1000, 1)
    m["overall_mm"] = mm(hi.y - lo.y)
    m["height_mm"] = mm(hi.z - lo.z)
    m["width_mm"] = mm(hi.x - lo.x)
    m["muzzle_y_mm"], m["butt_y_mm"] = mm(lo.y), mm(hi.y)
    blo, bhi = kit.bounds_of([bpy.data.objects["AUG_Barrel"]])
    m["barrel_and_hider_mm"] = mm(bhi.y - blo.y)
    m["cc0_receiver"] = fitted.report()
    meshes = [ob for ob in bpy.data.objects if ob.type == "MESH"
              and not ob.name.startswith(scene.CUT_PREFIX)]
    counts = kit.all_tris(meshes)
    m["tris_per_object"] = counts
    m["tris_per_module"] = {k: sum(counts.get(n, 0) for n in names)
                            for k, names in MODULES.items()}
    m["tris_gun_with_magazine"] = sum(v for k, v in m["tris_per_module"].items()
                                      if k not in OPTIONS.values())
    m["unassigned_objects"] = [n for n in counts
                               if not any(n in v for v in MODULES.values())]
    m["mm_per_px"] = round(frame.MM_PER_PX, 4)
    return m


def run_review(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    m = measure()
    path = REVIEW.side(sc, os.path.join(out, "left.png"))
    m["silhouette"] = REVIEW.compare(path, os.path.join(out, "left_vs_imfdb.png"))
    REVIEW.views(sc, out)
    REVIEW.joins(sc, out)
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(m, f, indent=2)
    print("AUG REVIEW", json.dumps({k: v for k, v in m.items() if k != "tris_per_object"},
                                   indent=1))


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = _arg(argv, "--out", MASTER)
    texel = build(rebake="--bake" in argv, keep_hidden="--keep-hidden" in argv)
    print("AUG TEXEL", json.dumps(texel))
    m = measure()
    m.pop("tris_per_object")
    print("AUG BUILD", json.dumps(m, indent=1))
    sc = bpy.context.scene
    if "--options" in argv:
        show_options(*OPTIONS)
    if "--shots" in argv:
        REVIEW.shots(sc, _arg(argv, "--shots"))
        REVIEW.cleanup()
    if "--review" in argv:
        run_review(_arg(argv, "--review"))
        REVIEW.cleanup()
    if "--studio" in argv:
        studio.run(_arg(argv, "--studio"))
    if "--live" in argv:
        def shots(d):
            REVIEW.shots(sc, d)
            run_review(d)
            studio.run(d)
        live.publish(frame.WEAPON, _arg(argv, "--live"), shots, REVIEW.cleanup)
    if "--out" in argv or "--live" not in argv:
        live.save(out)
    if "--master" in argv:
        bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True, copy=True)


main()
