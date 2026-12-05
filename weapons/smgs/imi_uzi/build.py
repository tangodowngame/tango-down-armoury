import json
import os
import sys

import bmesh
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

from weapon_kit import build as kit
from weapon_kit import live, scene, uv

from uzi import (barrel, frame, handguard, lower, magazine, receiver, shading,
                 stock)
from uzi.review import REVIEW

MASTER = os.path.join(REPO, "out", "masters", "uzi_master.blend")
STOCKS = {"folded": "Stock_Folded", "extended": "Stock_Extended"}

MODULES = {
    "receiver": ("UZI_Receiver", "UZI_ReceiverDetail", "UZI_Cover", "UZI_RearSight",
                 "UZI_FrontSight", "UZI_Bolt", "UZI_CockingKnob", "UZI_SlingSwivel"),
    "barrel": ("UZI_Barrel", "UZI_BarrelNut"),
    "fore-end": ("UZI_Handguard",),
    "trigger group": ("UZI_Housing", "UZI_HousingPins", "UZI_GripFrame", "UZI_GripPanels",
                      "UZI_TriggerGuard", "UZI_Trigger", "UZI_GripSafety", "UZI_Selector",
                      "UZI_MagRelease"),
    "stock folded": ("UZI_StockFolded",),
    "stock extended": ("UZI_StockExtended",),
    "magazine": ("UZI_Mag32",),
}


def build(stock_name="folded", textured=False, rebake=False):
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    receiver.build()
    barrel.build()
    handguard.build()
    lower.build()
    stock.build()
    magazine.build()
    bpy.context.view_layer.update()
    meshes = [ob for ob in bpy.data.objects
              if ob.type == "MESH" and not ob.name.startswith(scene.CUT_PREFIX)]
    uv.apply_stacks(meshes)
    cleaned = clean(meshes)
    if cleaned:
        print("UZI CLEAN %s" % json.dumps(cleaned))
    texel = texture(rebake) if textured or rebake else None
    invalid = validate()
    if invalid:
        print("UZI VALIDATE removed invalid geometry from %s" % ", ".join(invalid))
    show_stock(stock_name)
    return texel


SLIVER = 1e-5


def clean(meshes):
    out = {}
    for ob in meshes:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        before = len(bm.faces)
        bmesh.ops.dissolve_degenerate(bm, dist=SLIVER, edges=bm.edges)
        flat = [f for f in bm.faces if f.calc_area() < 1e-10]
        if flat:
            bmesh.ops.delete(bm, geom=flat, context="FACES_ONLY")
        if len(bm.faces) != before:
            bm.to_mesh(ob.data)
            out[ob.name] = before - len(bm.faces)
        bm.free()
    return out


def validate():
    return [ob.name for ob in bpy.data.objects
            if ob.type == "MESH" and not ob.name.startswith(scene.CUT_PREFIX)
            and ob.data.validate(verbose=True)]


def texture(rebake=False):
    from uzi import texsets
    return kit.texture(texsets.TEXSETS, None, rebake, None, shading.names())


def show_stock(name):
    for key, col in STOCKS.items():
        kit.show([col], key == name)


def measure():
    m = {}
    for key, col in STOCKS.items():
        show_stock(key)
        lo, hi = kit.bounds(["Base", col, "Mag_32"])
        m["overall_%s_mm" % key] = round((hi.y - lo.y) * 1000, 1)
        m["height_%s_mm" % key] = round((hi.z - lo.z) * 1000, 1)
        m["width_%s_mm" % key] = round((hi.x - lo.x) * 1000, 1)
    show_stock("folded")
    m["barrel_mm"] = round((frame.CHAMBER_Y - frame.MUZZLE_Y) * 1000, 1)
    blo, bhi = kit.bounds_of([bpy.data.objects["UZI_Barrel"]])
    m["barrel_modelled_mm"] = round((bhi.y - blo.y) * 1000, 1)
    rlo, rhi = kit.bounds_of([bpy.data.objects["UZI_Receiver"]])
    m["receiver_length_mm"] = round((rhi.y - rlo.y) * 1000, 1)
    mlo, mhi = kit.bounds_of([bpy.data.objects["UZI_Mag32"]])
    m["magazine_mm"] = [round((mhi[i] - mlo[i]) * 1000, 1) for i in range(3)]
    m["rear_ear_to_floor_plate_mm"] = round((frame.Z(frame.REAR_EAR[1]) - mlo.z) * 1000, 1)
    meshes = [ob for ob in bpy.data.objects if ob.type == "MESH"
              and not ob.name.startswith(scene.CUT_PREFIX)]
    counts = kit.all_tris(meshes)
    m["tris_per_object"] = counts
    m["tris_per_module"] = {k: sum(counts.get(n, 0) for n in names)
                            for k, names in MODULES.items()}
    per = m["tris_per_module"]
    m["tris_gun_folded_with_magazine"] = sum(v for k, v in per.items()
                                             if k != "stock extended")
    m["tris_gun_extended_with_magazine"] = sum(v for k, v in per.items()
                                               if k != "stock folded")
    m["unassigned_objects"] = [n for n in counts
                               if not any(n in v for v in MODULES.values())]
    m["mm_per_px"] = round(frame.MM_PER_PX, 4)
    return m


def run_review(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    m = measure()
    path = REVIEW.side(sc, os.path.join(out, "right.png"))
    m["silhouette"] = REVIEW.compare(path, os.path.join(out, "right_vs_imfdb01.png"))
    REVIEW.views(sc, out)
    REVIEW.joins(sc, out)
    show_stock("extended")
    REVIEW.side(sc, os.path.join(out, "right_extended.png"), whole=True)
    REVIEW.views(sc, os.path.join(out, "extended"))
    show_stock("folded")
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(m, f, indent=2)
    print("UZI REVIEW", json.dumps({k: v for k, v in m.items() if k != "tris_per_object"},
                                   indent=1))


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = _arg(argv, "--out", MASTER)
    stock_name = _arg(argv, "--stock", "folded")
    texel = build(stock_name, "--texture" in argv, "--bake" in argv)
    if texel:
        print("UZI TEXEL", json.dumps(texel))
    m = measure()
    m.pop("tris_per_object")
    print("UZI BUILD", json.dumps(m, indent=1))
    show_stock(stock_name)
    sc = bpy.context.scene
    if "--review" in argv:
        run_review(_arg(argv, "--review"))
        REVIEW.cleanup()
    if "--studio" in argv:
        from uzi import studio
        studio.run(_arg(argv, "--studio"), show_stock)
    if "--live" in argv:
        live.publish(frame.WEAPON, _arg(argv, "--live"), lambda d: REVIEW.shots(sc, d),
                     REVIEW.cleanup)
    show_stock("folded")
    if "--out" in argv or "--live" not in argv:
        live.save(out)


main()
