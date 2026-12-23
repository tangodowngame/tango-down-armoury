import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"),
                 os.path.join(REPO, "weapons", "attachments")]

import outdir
from attachments import shading as attachment_shading
from weapon_kit import build as kit
from weapon_kit import scene

from mp5 import (barrel, cmag, dot_sight, frame, handguard, handguard_light,
                 m68_sight, mag_window, magazine, markings, receiver, review, shading, sights, stocks,
                 studio, suppressor, texsets, trigger_group, variant_review, variants)

MASTER = outdir.master("mp5_master.blend")
REFERENCE = frame.FRAME.reference
PARTS = (receiver, barrel, sights, handguard, trigger_group, stocks, magazine, cmag, dot_sight,
         m68_sight, suppressor, handguard_light, mag_window) + variants.MODULES


def build(stock="Stock_Fixed", rebake=False):
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    bpy.context.view_layer.update()
    texel = texture(rebake)
    show_stock(stock)
    show_options()
    show_variant(None)
    return texel


def texture(rebake=False):
    boost = (markings.on_markings, markings.BOOST)
    boosts = {"MP5_TriggerHousing": boost, "MP5K_TriggerHousing": boost}
    return kit.texture(texsets.TEXSETS, boosts, rebake, texsets.recolour,
                       shading.names() + attachment_shading.names(),
                       [markings.NAME] + attachment_shading.images())


OPTIONS = ("Mag_CMag", "Sight_Dot", "Sight_M68", "Suppressor", "Handguard_Light", "Mag_Window")


def show_options(*names):
    for col in OPTIONS:
        c = bpy.data.collections[col]
        c.hide_render = c.hide_viewport = col not in names
    if "Sight_M68" in names:
        kit.show(["Sight_Dot"], False)
    m = bpy.data.collections["Mag_30"]
    m.hide_render = m.hide_viewport = "Mag_CMag" in names or "Mag_Window" in names
    if "Mag_CMag" in names:
        w = bpy.data.collections["Mag_Window"]
        w.hide_render = w.hide_viewport = True
    h = bpy.data.objects["MP5_Handguard"]
    h.hide_render = h.hide_viewport = "Handguard_Light" in names


def show_variant(name):
    spec = variants.VARIANTS.get(name, {"collections": (), "drop": ()})
    for col in variants.COLLECTIONS:
        c = bpy.data.collections[col]
        c.hide_render = c.hide_viewport = col not in spec["collections"]
    for col in ("Base",) + variants.COLLECTIONS:
        for ob in bpy.data.collections[col].objects:
            ob.hide_render = ob.hide_viewport = ob.name in spec["drop"]
    if name is not None:
        for col in ("Stock_Fixed", "Stock_Slide"):
            c = bpy.data.collections[col]
            c.hide_render = c.hide_viewport = col not in spec["collections"]


def variant_objects(name):
    spec = variants.VARIANTS[name]
    cols = ("Base", "Mag_30") + spec["collections"]
    return [ob for c in cols for ob in bpy.data.collections[c].objects
            if ob.type == "MESH" and ob.name not in spec["drop"]]


def show_stock(name):
    for col in ("Stock_Fixed", "Stock_Slide"):
        c = bpy.data.collections[col]
        c.hide_render = c.hide_viewport = col != name


def measure():
    lo, hi = kit.bounds(("Base", "Stock_Fixed", "Mag_30"))
    slo, shi = kit.bounds(("Base", "Stock_Slide"))
    blo, bhi = kit.bounds_of([bpy.data.objects["MP5_Barrel"]])
    meshes = [ob for col in frame.COLLECTIONS if col != scene.CUTTERS
              for ob in bpy.data.collections[col].objects if ob.type == "MESH"]
    tris = kit.all_tris(meshes)
    base_tris = {ob.name: kit.tris(ob, evaluated=False) for ob in meshes}

    def total(cols):
        return sum(t for n, t in tris.items()
                   if bpy.data.objects[n].users_collection[0].name in cols)
    mm = lambda v: round(v * 1000, 1)
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y),
        "sight_radius_mm": mm(frame.REAR_SIGHT_Y - frame.FRONT_POST_Y),
        "slide_extended_overall_mm": mm(shi.y - slo.y),
        "muzzle_y_mm": mm(lo.y),
        "butt_y_mm": mm(hi.y),
        "top_z_mm": mm(hi.z),
        "bottom_z_mm": mm(lo.z),
        "tris": tris,
        "tris_before_modifiers": base_tris,
        "tris_base_fixed_mag30": total(("Base", "Stock_Fixed", "Mag_30")),
        "tris_base_slide_mag30": total(("Base", "Stock_Slide", "Mag_30")),
        "tris_options": {col: total((col,)) for col in OPTIONS},
        "tris_base_fixed_mag30_light": total(("Base", "Stock_Fixed", "Mag_30",
                                              "Handguard_Light")) - tris["MP5_Handguard"],
        "variants": {name: _variant_measure(name, tris) for name in variants.VARIANTS},
    }


def _variant_measure(name, tris):
    obs = variant_objects(name)
    lo, hi = kit.bounds_of(obs)
    mm = lambda v: round(v * 1000, 1)
    return {"overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z),
            "width_mm": mm(hi.x - lo.x), "muzzle_y_mm": mm(lo.y), "butt_y_mm": mm(hi.y),
            "tris": sum(tris[ob.name] for ob in obs)}


def run_review(out, stock):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    left = os.path.join(out, "left.png")
    review.left(sc, left)
    report = {"measured": measure()}
    report["fixed_vs_reference"] = review.compare(REFERENCE, left,
                                                  os.path.join(out, "left_vs_reference.png"))
    review.views(sc, out)
    show_stock("Stock_Slide")
    slide = os.path.join(out, "left_slide.png")
    review.left(sc, slide)
    report["slide_vs_reference"] = review.compare(REFERENCE, slide,
                                                  os.path.join(out, "left_slide_vs_reference.png"))
    review.views(sc, out, tag="_slide")
    review.slide_shots(sc, out)
    show_stock("Stock_Fixed")
    review.closeups(sc, out)
    review.option_shots(sc, out, show_options)
    review.wire_sheet(sc, out)
    show_stock(stock)
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


def main(argv):
    args = argv[argv.index("--") + 1:] if "--" in argv else []
    out = args[args.index("--out") + 1] if "--out" in args else MASTER
    slide = "--stock" in args and args[args.index("--stock") + 1] == "slide"
    stock = "Stock_Slide" if slide else "Stock_Fixed"
    texel = build(stock, rebake="--bake" in args)
    print("texel density", json.dumps(texel))
    if "--furniture" in args:
        texsets.furniture(args[args.index("--furniture") + 1])
    if "--options" in args:
        show_options(*OPTIONS)
    if "--measure" in args:
        print(json.dumps(measure(), indent=2))
    if "--review" in args:
        run_review(args[args.index("--review") + 1], stock)
    if "--variant-review" in args:
        variant_review.run(args[args.index("--variant-review") + 1], show_variant,
                           variant_objects)
    if "--studio" in args:
        studio.run(args[args.index("--studio") + 1], show_stock, show_options,
                   texsets.furniture)
        show_stock(stock)
    review.cleanup()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main(sys.argv)
