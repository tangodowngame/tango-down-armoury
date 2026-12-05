import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

from magazines import ak545, ak762, ak_options, stanag
from magazines import shading as magazine_shading
from weapon_kit import build as kit
from weapon_kit import live, scene

from akm import ak74, aks74u, barrel, frame, furniture, inferred, receiver, shading
from akm import studio, texsets
from akm.review import REVIEW, REVIEW74, REVIEWU

MASTER = os.path.join(REPO, "out", "masters", "akm_master.blend")
REVIEWS = {"AKM": REVIEW, "AK74": REVIEW74, "AKS74U": REVIEWU}
PUBLISHED_MM = {"AKM": 880.0, "AK74": 943.0, "AKS74U": 735.0}
BARREL = {"AKM": "AKM_Barrel", "AK74": "AK74_Barrel", "AKS74U": "AKSU_Barrel"}

MODULES = {
    "receiver": ("AKM_Receiver", "AKM_ReceiverDetail", "AKM_TriggerGuard", "AKM_Trigger", "AKM_MagCatch",
                 "AKM_Selector", "AKM_BoltCarrier"),
    "AKM top cover": ("AKM_TopCover", "AKM_TopCoverRibs", "AKM_CoverButton", "AKM_RearSight",
                      "AKM_RearSightLeaf"),
    "AKM barrel group": ("AKM_Barrel", "AKM_GasBlock", "AKM_FrontSight", "AKM_FrontSightEars",
                         "AKM_FrontSightPost", "AKM_Brake",
                         "AKM_CleaningRod", "AKM_HandguardRetainer"),
    "AKM furniture": ("AKM_HandguardUpper", "AKM_HandguardCap", "AKM_HandguardLower",
                      "AKM_Grip"),
    "AKM stock": ("AKM_Stock", "AKM_ButtPlate", "AKM_SlingSwivel", "AKM_StockTang",
                  "AKM_TangScrew"),
    "7.62 magazine": ("AK762_Mag30", "AK762_Rounds"),
    "AK-74 barrel group": ("AK74_Barrel", "AK74_GasBlock", "AK74_FrontSight",
                           "AK74_FrontSightEars", "AK74_FrontSightPost", "AK74_Brake",
                           "AK74_CleaningRod", "AK74_HandguardRetainer"),
    "AK-74 furniture": ("AK74_HandguardUpper", "AK74_HandguardCap", "AK74_HandguardLower",
                        "AK74_Grip"),
    "AK-74 stock": ("AK74_Stock", "AK74_ButtPlate", "AK74_StockTang", "AK74_TangScrew"),
    "5.45 magazine": ("AK545_Mag30", "AK545_Rounds"),
    "AKS-74U top cover": ("AKSU_TopCover", "AKSU_TopCoverRibs", "AKSU_CoverButton",
                          "AKSU_RearSight", "AKSU_RearSightFlip", "AKSU_HingeBlock"),
    "AKS-74U front end": ("AKSU_Barrel", "AKSU_FrontSight", "AKSU_FrontSightEars",
                          "AKSU_FrontSightPost",
                          "AKSU_Booster", "AKSU_FlashCone"),
    "AKS-74U furniture": ("AKSU_HandguardUpper", "AKSU_HandguardLower", "AKSU_Grip"),
    "AKS-74U stock": ("AKSU_StockHinge", "AKSU_Stock"),
}
MODULES.update({o.label: o.objects() for o in ak_options.OPTIONS})
VARIANT_MODULES = {
    "AKM": ("receiver", "AKM top cover", "AKM barrel group", "AKM furniture", "AKM stock",
            "7.62 magazine"),
    "AK74": ("receiver", "AKM top cover", "AK-74 barrel group", "AK-74 furniture",
             "AK-74 stock", "5.45 magazine"),
    "AKS74U": ("receiver", "AKS-74U top cover", "AKS-74U front end", "AKS-74U furniture",
               "AKS-74U stock", "5.45 magazine"),
}


def show_variant(name):
    kit.show([c for c in frame.COLLECTIONS if c != scene.CUTTERS], False)
    kit.show(frame.variant_collections(name), True)
    bpy.context.view_layer.update()


def build():
    if os.path.exists(frame.SOURCE):
        frame.make_reference()
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources()))
    receiver.build()
    barrel.build()
    furniture.build()
    well = stanag.well_matrix(frame.MAG_CATCH, frame.MAG_TILT)
    mag = magazine_shading.material
    ak762.place(well, mag("AKEnamel"), mag("SteelCase"), mag("Copper"))
    ak74.build()
    ak545.place(well, mag("AKPlum"), mag("AKSteel"), mag("SteelCase"), mag("Copper"))
    aks74u.build()
    for option in ak_options.OPTIONS:
        option.place(well, mag)
    show_variant("AKM")


def texture(rebake=False):
    magazine_shading.set_properties()
    texel = kit.texture(texsets.TEXSETS, None, rebake, None,
                        shading.names() + magazine_shading.names(), ())
    show_variant("AKM")
    return texel


def measure(name, counts):
    m = {}
    lo, hi = kit.bounds(frame.variant_collections(name))
    m["overall_mm"] = round((hi.y - lo.y) * 1000, 1)
    m["published_overall_mm"] = PUBLISHED_MM[name]
    m["overall_residual_mm"] = round(m["overall_mm"] - PUBLISHED_MM[name], 1)
    m["height_mm"] = round((hi.z - lo.z) * 1000, 1)
    m["width_mm"] = round((hi.x - lo.x) * 1000, 1)
    b_lo, _ = kit.bounds_of([bpy.data.objects[BARREL[name]]])
    m["barrel_from_bolt_face_mm"] = round((frame.BOLT_FACE_Y - b_lo.y) * 1000, 1)
    rlo, rhi = kit.bounds_of([bpy.data.objects["AKM_Receiver"]])
    m["receiver_length_mm"] = round((rhi.y - rlo.y) * 1000, 1)
    m["tris_per_module"] = {k: sum(counts.get(n, 0) for n in MODULES[k])
                            for k in VARIANT_MODULES[name]}
    m["tris_gun_with_magazine"] = sum(m["tris_per_module"].values())
    return m


def counts():
    meshes = [ob for ob in bpy.data.objects if ob.type == "MESH"
              and not ob.name.startswith(scene.CUT_PREFIX)]
    c = kit.all_tris(meshes)
    unassigned = [n for n in c if not any(n in v for v in MODULES.values())]
    assert not unassigned, "objects in no module: %s" % unassigned
    return c


def run_review(out, tris):
    sc = bpy.context.scene
    for name, review in REVIEWS.items():
        d = os.path.join(out, name.lower())
        os.makedirs(d, exist_ok=True)
        show_variant(name)
        m = measure(name, tris)
        path = review.side(sc, os.path.join(d, "right.png"))
        m["silhouette"] = review.compare(path, os.path.join(d, "right_vs_picture.png"))
        if review.beside_:
            review.beside(sc, d)
        review.views(sc, d)
        review.joins(sc, d)
        with open(os.path.join(d, "measurements.json"), "w") as f:
            json.dump(m, f, indent=2)
        print("AKM REVIEW", name, json.dumps(m, indent=1))
    from akm import review as akm_review
    d = os.path.join(out, "magazines")
    os.makedirs(d, exist_ok=True)
    akm_review.magazines(sc, d, ("Mag_AK762", "Mag_AK545"))
    with open(os.path.join(out, "INFERRED.md"), "w") as f:
        f.write(inferred.markdown())
    show_variant("AKM")


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build()
    tris = counts()
    if "--master" in argv and "--bake" not in argv:
        raise SystemExit("build_akm.py: --master needs --bake")
    if "--texture" in argv or "--bake" in argv:
        print("AKM TEXEL", json.dumps(texture("--bake" in argv)))
    for name in REVIEWS:
        show_variant(name)
        print("AKM BUILD", name, json.dumps(measure(name, tris), indent=1))
    show_variant("AKM")
    sc = bpy.context.scene
    if "--review" in argv:
        run_review(_arg(argv, "--review"), tris)
        REVIEW.cleanup()
    if "--live" in argv:
        def shots(d):
            for name, review in REVIEWS.items():
                show_variant(name)
                sub = os.path.join(d, name.lower())
                review.shots(sc, sub)
                review.views(sc, sub)
            show_variant("AKM")
        live.publish(frame.WEAPON, _arg(argv, "--live"), shots, REVIEW.cleanup)
    if "--studio" in argv:
        studio.run(_arg(argv, "--studio"), show_variant)
    if "--master" in argv:
        show_variant("AKM")
        bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True, copy=True)
    if "--out" in argv:
        show_variant(_arg(argv, "--variant", "AKM"))
        live.save(_arg(argv, "--out"))


main()
