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
from magazines import cmag556, stanag, stanag_window
from magazines import shading as magazine_shading
from weapon_kit import build as kit
from weapon_kit import live, scene, uv

from m4 import (barrel, carry_handle, clearance, fitted, frame, grip, handguard,
                inferred, kac_qd, launcher, lower, m16_barrel, m16_handguard, m16_lower, m16_stock,
                m16a2_copies, m16a2_receivers, m68, m733_front, m733_receivers, m733_stock,
                markings, shading, stock, studio, texsets, torch, trigger_group, upper, variants)
from m4.review import REVIEW, WINDOW_SHOTS, closeups, variant_review

MASTER = outdir.master("m4_master.blend")
VARIANTS = variants.VARIANTS

MODULES = {
    "lower": ("M4_Lower", "M4_TriggerGuard", "M4_PivotPin", "M4_TakedownPin",
              "M4_MagRelease", "M4_BoltCatch"),
    "trigger group": ("M4_Trigger", "M4_Selector"),
    "grip": ("M4_Grip",),
    "upper": ("M4_Upper", "M4_Rail", "M4_PortCover", "M4_ChargingHandle", "M4_BoltCarrier",
              "M4_ForwardAssist"),
    "barrel": ("M4_Barrel", "M4_FlashHider", "M4_BarrelNut", "M4_FrontSightBase",
               "M4_HandguardCap"),
    "handguard": ("M4_HandguardTop", "M4_HandguardBottom"),
    "stock": ("M4_ReceiverExtension", "M4_StockSlide", "M4_SlingLoop"),
    "magazine": ("STANAG_Mag30", "STANAG_Follower", "STANAG_Rounds"),
    "carry handle": ("M4_CarryHandle", "M4_CarryHandleKnobs"),
    "M68": ("M4_M68Mount", "M4_M68Riser", "M4_M68Knob", "M4_SightM68"),
    "KAC QD": ("M4_KACHider", "M4_KACCan", "M4_KACCap"),
    "torch": ("M4_TorchClamp", "M4_TorchRing", "M4_Torch"),
    "C-Mag": ("CMAG_Mag100", "CMAG_Rounds"),
    "STANAG window": ("STANAGW_Mag30", "STANAGW_Follower", "STANAGW_Rounds"),
    "M203": ("M4_M203Receiver", "M4_M203Grip", "M4_M203Trigger", "M4_M203Guard", "M4_M203Catch",
             "M4_M203Sight", "M4_M203Leaf"),
    "M203 round": ("M4_Round40x46",),
    "M203 on the carbine": ("M4_M203Barrel9", "M4_M203Shield", "M4_M203Saddle", "M4_M203Cap"),
    "M203 on the rifles": ("M4_M203Barrel12", "M16_M203Cover", "M16_M203Shield", "M16_M203Cap"),
}
VARIANT_MODULES = {
    "M16 lower": ("M16_Lower",),
    "M16 barrel": ("M16_Barrel", "M16_FlashHider", "M16_BarrelNut", "M16_FrontSightBase",
                   "M16_HandguardCap"),
    "M16 handguard": ("M16_HandguardTop", "M16_HandguardBottom"),
    "M16A2 receivers": ("M16A2_Upper", "M16A2_Lower", "M16A2_Trigger",
                        "M16A2_RearSight"),
    "M16A2 copies": ("M16A2_PortCover", "M16A2_ChargingHandle", "M16A2_BarrelNut",
                     "M16A2_HandguardCap"),
    "733 receivers": ("M733_Upper", "M733_Lower", "M733_RearSight", "M733_PortCover"),
    "733 front": ("M733_Barrel", "M733_FlashHider", "M733_HandguardCap", "M733_HandguardTop",
                  "M733_HandguardBottom"),
    "733 stock": ("M733_Tube", "M733_StockSlide", "M733_StockLatch"),
    "A2 stock": ("M16_Stock", "M16_ButtPlate", "M16_ButtScrews", "M16_SlingSwivel"),
}
OPTION_MODULES = {"Sight_CarryHandle": "carry handle", "Sight_M68": "M68",
                  "Muzzle_KAC_QD": "KAC QD", "Torch_Clamp": "torch",
                  "Mag_CMag": "C-Mag", "Mag_STANAG_Window": "STANAG window",
                  "Launcher_M203": "M203"}
LAUNCHER_MODULES = {"M4A1": ("M203", "M203 round", "M203 on the carbine"),
                    "M16A4": ("M203", "M203 round", "M203 on the rifles"),
                    "M16A2": ("M203", "M203 round", "M203 on the rifles")}

OPTIONS = {
    "Sight_CarryHandle": {"needs": (), "hides": (), "replaces": (), "excludes": ()},
    "Sight_M68": {"needs": ("Sight_CarryHandle",), "hides": (), "replaces": (),
                  "excludes": ()},
    "Muzzle_KAC_QD": {"needs": (), "hides": ("M4_FlashHider",), "replaces": (),
                      "excludes": ()},
    "Torch_Clamp": {"needs": (), "hides": (), "replaces": (), "excludes": (),
                    "variants": {"side": ("left", "right")}},
    "Mag_CMag": {"needs": (), "hides": (), "replaces": ("Mag_STANAG",),
                 "excludes": ("Mag_STANAG_Window",)},
    "Mag_STANAG_Window": {"needs": (), "hides": (), "replaces": ("Mag_STANAG",),
                          "excludes": ("Mag_CMag",)},
    # "brings" and "hides_on" hold for one rifle; the torch's band goes round the lower handguard
    "Launcher_M203": {"needs": (), "hides": ("M4_HandguardBottom", "M4_HandguardCap"),
                      "replaces": (), "excludes": ("Torch_Clamp",),
                      "brings": {"M4A1": ("Launcher_M203_M4",), "M16A4": ("Launcher_M203_M16",),
                                 "M16A2": ("Launcher_M203_M16",)},
                      "hides_on": {"M16A4": ("M4_HandguardTop",), "M16A2": ("M4_HandguardTop",)}},
}
FITTED = tuple(n for n in OPTIONS if n not in ("Mag_STANAG_Window", "Launcher_M203"))

STUDIO_FITTED = tuple(n for n in FITTED if not OPTIONS[n]["replaces"])

SPARE_DROP = -0.30
SPARES = {"Mag_STANAG_Window": (0.0, 0.12, SPARE_DROP), "Mag_CMag": (0.0, -0.16, SPARE_DROP),
          "Launcher_M203": (0.0, 0.0, 2 * SPARE_DROP)}


def preview_layout():
    from mathutils import Vector
    unplaced = [n for n, spec in OPTIONS.items()
                if (spec["replaces"] or spec["excludes"]) and n not in SPARES]
    assert not unplaced, "the preview has no place in its spare row for %s" % unplaced
    show_options(*(n for n in variants.offered(OPTIONS, _shown) if n not in SPARES))
    moved = []
    for col, offset in SPARES.items():
        if col not in variants.offered(OPTIONS, _shown):
            continue
        cols = (col,) + variants.brought(OPTIONS, (col,), _shown)
        kit.show(cols, True)
        members = {ob.name: ob for c in cols for ob in bpy.data.collections[c].objects}
        for ob in members.values():
            if ob.parent is None or ob.parent.name not in members:
                moved.append((ob, ob.location.copy(), ob.hide_viewport, ob.hide_render))
                ob.location += Vector(offset)
    for name in {o for n in FITTED for o in variants.swap(OPTIONS[n]["hides"], _shown)}:
        ob = bpy.data.objects[name]
        moved.append((ob, ob.location.copy(), ob.hide_viewport, ob.hide_render))
        ob.hide_viewport = ob.hide_render = False
        ob.location.z += SPARE_DROP
    bpy.context.view_layer.update()

    def put_back():
        for ob, loc, hv, hr in moved:
            ob.location, ob.hide_viewport, ob.hide_render = loc, hv, hr
        show_options()
        bpy.context.view_layer.update()
    return put_back


_shown = variants.DEFAULT


def show_variant(name, *options):
    global _shown
    spec = VARIANTS[name]
    _shown = name
    for col in variants.COLLECTIONS:
        kit.show([col], col in spec["collections"])
    bpy.data.objects[variants.MUZZLE_ROOT].location.y = kac_qd.HIDER_REAR_Y + spec["muzzle_shift"]
    launcher.set_rifle(name)
    show_options(*options)
    bpy.context.view_layer.update()


def variant_objects(name):
    drop = variants.dropped(name)
    return [ob for c in variants.collections(name) for ob in bpy.data.collections[c].objects
            if ob.type == "MESH" and ob.name not in drop]


def show_options(*names):
    names = set(names)
    refused = names - set(variants.offered(OPTIONS, _shown))
    assert not refused, "%s has no place for %s" % (_shown, sorted(refused))
    for n in names:
        clash = names & set(OPTIONS[n]["excludes"])
        assert not clash, "%s cannot be shown with %s" % (n, sorted(clash))
    for n in list(names):
        names |= set(OPTIONS[n]["needs"])
    shown = names | set(variants.brought(OPTIONS, names, _shown))
    for col in frame.OPTIONS + frame.LAUNCHER:
        kit.show([col], col in shown)
    if "Sight_CarryHandle" in names:
        kit.show(["Sight_CarryHandle"], True)
    hidden = variants.hidden(OPTIONS, names, _shown)
    for n in variants.switched(OPTIONS):
        ob = bpy.data.objects[n]
        ob.hide_viewport = ob.hide_render = n in hidden
    replaced = {c for n in names for c in OPTIONS[n]["replaces"]}
    for c in {c for spec in OPTIONS.values() for c in spec["replaces"]}:
        kit.show([c], c not in replaced)


PASSES = [
    ("upper-lower", ("M4_Upper", "M4_Rail", "M4_Lower", "M4_TriggerGuard", "M4_PivotPin",
                     "M4_TakedownPin")),
    ("carry-handle", ("M4_CarryHandle", "M4_CarryHandleKnobs")),
    ("grip-trigger", ("M4_Grip", "M4_Trigger", "M4_Selector")),
    ("stock", ("M4_ReceiverExtension", "M4_StockSlide")),
    ("barrel-fsb", ("M4_Barrel", "M4_FlashHider", "M4_BarrelNut", "M4_FrontSightBase",
                    "M4_HandguardCap", "M4_HandguardTop", "M4_HandguardBottom")),
    ("moving-parts", ("M4_ChargingHandle", "M4_BoltCarrier", "M4_PortCover",
                      "M4_ForwardAssist", "M4_MagRelease", "M4_BoltCatch")),
]


TORCH_SIDE = 1


def build(variant=variants.DEFAULT, passes=len(PASSES), rebake=False, textured=True):
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    lower.build()
    trigger_group.build()
    grip.build()
    upper.build()
    barrel.build()
    handguard.build()
    stock.build()
    well = stanag.well_matrix(frame.MAG_CATCH, frame.MAG_TILT)
    mat = magazine_shading.material
    stanag.place(well, mat("MagAlu"), mat("Follower"), mat("Brass"), mat("Copper"))
    carry_handle.build()
    m68.build()
    kac_qd.build()
    cmag556.place(well, mat("CMagPolymer"), mat("Brass"), mat("Copper"))
    stanag_window.place(well, mat("MagAlu"), mat("Follower"), mat("Brass"), mat("Copper"))
    fitted.swap([n for _, names in PASSES[:passes] for n in names])
    fitted.trim()
    torch.build(TORCH_SIDE)
    m16_lower.build()
    m16_barrel.build()
    m16_handguard.build()
    m16_stock.build()
    m16a2_receivers.build()
    m16a2_copies.build()
    m733_receivers.build()
    m733_front.build()
    m733_stock.build()
    launcher.build()
    shading.set_properties()
    bpy.context.view_layer.update()
    texel = texture(rebake) if textured else untextured()
    stock.set_position(frame.STOCK_MASTER_POSITION)
    show_variant(variant)
    return texel


def _on_lower_sides(face):
    c = face.calc_center_median()
    return abs(face.normal.x) > 0.9 and c.z > -0.004 and abs(c.x) > 0.015


MARKINGS_BOOST = 1.6
LINER_BOOST = 0.4
BOOSTS = {"M4_Lower": (_on_lower_sides, MARKINGS_BOOST),
          "M16_Lower": (_on_lower_sides, MARKINGS_BOOST),
          "M16A2_Lower": (_on_lower_sides, MARKINGS_BOOST),
          "M733_Lower": (m733_receivers.lettered, MARKINGS_BOOST),
          "M733_Upper": (m733_receivers.inside, LINER_BOOST),
          "M733_Barrel": (m733_front.covered, LINER_BOOST),
          "M733_StockSlide": (m733_stock.inside, LINER_BOOST),
          "M733_HandguardTop": (m16_handguard.inside, LINER_BOOST),
          "M733_HandguardBottom": (m16_handguard.inside, LINER_BOOST),
          "M16_HandguardTop": (m16_handguard.inside, LINER_BOOST),
          "M16_HandguardBottom": (m16_handguard.inside, LINER_BOOST)}


def untextured():
    """Every part's modifiers applied under the procedural finishes: no UVs, nothing baked."""
    state = uv.shown_all()
    uv.apply_stacks([ob for ob in bpy.data.objects
                     if ob.type == "MESH" and not ob.name.startswith(scene.CUT_PREFIX)])
    uv.put_back(state)


def texture(rebake=False):
    return kit.texture(texsets.TEXSETS, BOOSTS, rebake,
                       None, shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure():
    showing = _shown
    show_variant(variants.DEFAULT)
    m = {}
    lengths = []
    for n in range(1, frame.STOCK_POSITIONS + 1):
        stock.set_position(n)
        slo, shi = kit.bounds(["Base", "Stock_Slide", "Mag_STANAG"])
        lengths.append(round((shi.y - slo.y) * 1000, 1))
    stock.set_position(frame.STOCK_MASTER_POSITION)
    m["overall_closed_mm"], m["overall_open_mm"] = lengths[0], lengths[-1]
    m["overall_by_stock_position_mm"] = lengths
    m["stock_master_position"] = frame.STOCK_MASTER_POSITION
    lo, hi = kit.bounds(["Base", "Stock_Slide", "Mag_STANAG"])
    b_lo, _ = kit.bounds_of([bpy.data.objects["M4_Barrel"]])
    m["barrel_from_bolt_face_mm"] = round((frame.BOLT_FACE_Y - b_lo.y) * 1000, 1)
    m["barrel_without_hider_mm"] = round((frame.BOLT_FACE_Y - b_lo.y - frame.HIDER) * 1000, 1)
    clo, chi = kit.bounds(["Sight_CarryHandle"])
    m["carry_handle_top_above_bore_mm"] = round((chi.z - frame.BORE_Z) * 1000, 1)
    m["height_carry_handle_to_floor_plate_mm"] = round((chi.z - lo.z) * 1000, 1)
    m["height_without_handle_mm"] = round((hi.z - lo.z) * 1000, 1)
    rlo, rhi = kit.bounds_of([bpy.data.objects[n] for n in ("M4_Upper", "M4_Lower")])
    m["width_receivers_mm"] = round((rhi.x - rlo.x) * 1000, 1)
    ulo, uhi = kit.bounds_of([bpy.data.objects["M4_Upper"]])
    m["width_upper_body_mm"] = round((uhi.x - ulo.x) * 1000, 1)
    hlo, hhi = kit.bounds_of([bpy.data.objects[n] for n in MODULES["handguard"]])
    m["width_handguard_mm"] = round((hhi.x - hlo.x) * 1000, 1)
    m["height_handguard_mm"] = round((hhi.z - hlo.z) * 1000, 1)
    meshes = [ob for ob in bpy.data.objects if ob.type == "MESH"
              and not ob.name.startswith(scene.CUT_PREFIX)]
    counts = kit.all_tris(meshes)
    m["tris_per_object"] = counts
    m["tris_per_module"] = {k: sum(counts.get(n, 0) for n in names)
                            for k, names in MODULES.items()}
    options = set(OPTION_MODULES.values()) | {k for ks in LAUNCHER_MODULES.values() for k in ks}
    base = sum(v for k, v in m["tris_per_module"].items() if k not in options)
    m["tris_gun_with_magazine"] = base
    m["tris_with_carry_handle"] = base + m["tris_per_module"]["carry handle"]
    m["tris_per_option"] = {k: m["tris_per_module"][k] for k in OPTION_MODULES.values()}
    stood_in = sum(counts[n] for o in FITTED for n in OPTIONS[o]["hides"])
    m["tris_all_options_cmag"] = (base - m["tris_per_module"]["magazine"] - stood_in
                                  + sum(v for k, v in m["tris_per_option"].items()
                                        if k not in ("STANAG window", "M203")))
    m["tris_m203"] = {name: sum(m["tris_per_module"][k] for k in names)
                      for name, names in LAUNCHER_MODULES.items()}
    m["m68_line_of_sight_above_bore_mm"] = round(m68.line_of_sight_above_bore() * 1000, 1)
    m["cmag_face_area_by_normal_axis_mm2"] = cmag556.faces_by_axis(
        bpy.data.objects["CMAG_Mag100"])
    m["tris_per_variant_module"] = {k: sum(counts[n] for n in names)
                                    for k, names in VARIANT_MODULES.items()}
    m["variants"] = {name: _variant_measure(name, counts) for name in VARIANTS}
    modules = list(MODULES.values()) + list(VARIANT_MODULES.values())
    unassigned = [n for n in counts if not any(n in v for v in modules)]
    m["unassigned_objects"] = unassigned
    m["seams"] = {k: [round(c * 1000, 1) for c in v] for k, v in frame.SEAMS.items()}
    m["mm_per_px"] = round(frame.MM_PER_PX, 4)
    show_variant(showing)
    return m


def _variant_measure(name, counts):
    show_variant(name)
    obs = variant_objects(name)
    lo, hi = kit.bounds_of(obs)
    guard = kit.bounds_of([bpy.data.objects[n] for n in
                           variants.swap(MODULES["handguard"], name)])
    mm = lambda v: round(v * 1000, 1)
    return {"overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z),
            "width_mm": mm(hi.x - lo.x), "muzzle_y_mm": mm(lo.y), "butt_y_mm": mm(hi.y),
            "barrel_bolt_face_to_crown_mm": mm(frame.BOLT_FACE_Y - lo.y - frame.HIDER),
            "handguard_mm": mm(guard[1].y - guard[0].y),
            "tris_with_magazine": sum(counts[ob.name] for ob in obs)}


def run_review(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    m = measure()
    path = REVIEW.side(sc, os.path.join(out, "right.png"))
    m["silhouette"] = REVIEW.compare(path, os.path.join(out, "right_vs_colt.png"))
    stock.set_position(1)
    path = REVIEW.side(sc, os.path.join(out, "right_stock_closed.png"))
    m["silhouette_stock_closed"] = REVIEW.compare(
        path, os.path.join(out, "right_stock_closed_vs_colt.png"))
    stock.set_position(frame.STOCK_MASTER_POSITION)
    REVIEW.beside(sc, out)
    REVIEW.views(sc, out)
    REVIEW.joins(sc, out)
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(m, f, indent=2)
    with open(os.path.join(os.path.dirname(out.rstrip(os.sep)), "INFERRED.md"), "w") as f:
        f.write(inferred.markdown())
    print("M4 REVIEW", json.dumps({k: v for k, v in m.items()
                                   if k not in ("tris_per_object", "seams")}, indent=1))


NEAR = {
    "carry handle": ("M4_CarryHandle", "M4_CarryHandleKnobs"),
    "rail and upper": ("M4_Rail", "M4_Upper", "M4_ChargingHandle"),
    "barrel": ("M4_Barrel",),
    "A2 flash hider": ("M4_FlashHider",),
    "front sight base": ("M4_FrontSightBase",),
    "handguard cap": ("M4_HandguardCap",),
    "barrel nut and delta ring": ("M4_BarrelNut",),
    "round handguard": ("M4_HandguardTop", "M4_HandguardBottom"),
    "lower": ("M4_Lower", "M4_MagRelease", "M4_BoltCatch"),
    "trigger guard": ("M4_TriggerGuard", "M4_Trigger"),
    "grip": ("M4_Grip",),
    "STANAG": ("STANAG_Mag30", "STANAG_Follower", "STANAG_Rounds"),
}
OPTION_GROUPS = {"M68": MODULES["M68"], "KAC QD": MODULES["KAC QD"],
                 "torch": MODULES["torch"], "C-Mag": MODULES["C-Mag"],
                 "STANAG window": MODULES["STANAG window"]}
STANDS_IN = {"KAC QD": ("A2 flash hider",), "C-Mag": ("STANAG",),
             "STANAG window": ("STANAG",)}
NEVER_TOGETHER = {("C-Mag", "STANAG window")}


def run_clearance(variant, out=None):
    show_variant(variant)
    near = {k: variants.swap(v, variant) for k, v in NEAR.items()}
    without = {OPTION_MODULES[n] for n in VARIANTS[variant]["without"]}
    names = [n for n in OPTION_GROUPS if n not in without]
    groups = dict(near, **{n: OPTION_GROUPS[n] for n in names})
    pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]
             if (a, b) not in NEVER_TOGETHER]
    pairs += [(a, b) for a in names for b in NEAR if b not in STANDS_IN.get(a, ())]
    if "Launcher_M203" in variants.offered(OPTIONS, variant):
        groups["M203"] = tuple(n for k in LAUNCHER_MODULES[variant] for n in MODULES[k])
        gone = variants.hidden(OPTIONS, ("Launcher_M203",), variant)
        left = {k + ", with the M203": tuple(n for n in v if n not in gone) for k, v in near.items()}
        groups.update({k: v for k, v in left.items() if v})
        pairs += [("M203", k) for k, v in left.items() if v]
        pairs += [("M203", n) for n in names if n not in ("M203", "torch")]
    rows = clearance.measure(groups, pairs)
    rows.sort(key=lambda r: r["nearest_mm"])
    for r in rows:
        print("CLEARANCE %-6s %-14s %-26s %8.2f mm%s  %s" % (
            variant, r["a"], r["b"], r["nearest_mm"], "  OVERLAP" if r["overlap"] else "",
            r["between"]))
    if out:
        os.makedirs(out, exist_ok=True)
        tag = "" if variant == variants.DEFAULT else "_" + variant.lower()
        with open(os.path.join(out, "clearance%s.json" % tag), "w") as f:
            json.dump(rows, f, indent=1)
    return rows


def live_images():
    import shutil
    folder = live.out(frame.WEAPON, "live", "textures")
    os.makedirs(folder, exist_ok=True)
    moved = []
    for img in bpy.data.images:
        path = bpy.path.abspath(img.filepath) if img.filepath else ""
        if not path.endswith(".png") or not os.path.exists(path):
            continue
        dest = os.path.join(folder, os.path.basename(path))
        shutil.copyfile(path, dest)
        moved.append((img, img.filepath))
        img.filepath = dest
    return moved


def magazine_shots(look):
    from mathutils import Vector
    for col, ob_name, option in (("Mag_STANAG", "STANAG_Mag30", None),
                                 ("Mag_STANAG_Window", "STANAGW_Mag30", "Mag_STANAG_Window"),
                                 ("Mag_CMag", "CMAG_Mag100", "Mag_CMag")):
        show_options(*((option,) if option else ()))
        ob = bpy.data.objects[ob_name]
        home = ob.location.copy()
        ob.location.z -= 0.22
        bpy.context.view_layer.update()
        t = ob.matrix_world.translation
        tag = col.lower()
        look(tag + "_lips", t + Vector((0, 0, 0.02)), (0.16, -0.14, 0.14), 60, None, 1400,
             1000)
        look(tag + "_lips_close", t + Vector((0, -0.012, 0.027)), (0.05, 0.035, 0.09), 85,
             None, 1400, 1000)
        look(tag + "_floor", t + Vector((0, 0, -0.10)), (0.20, -0.12, -0.14), 60, None, 1400,
             1000)
        ob.location = home
    show_options()
    bpy.context.view_layer.update()


def _arg(argv, name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = _arg(argv, "--out", MASTER)
    global TORCH_SIDE
    TORCH_SIDE = -1 if "--torch-right" in argv else 1
    variant = _arg(argv, "--variant", variants.DEFAULT)
    texel = build(variant, passes=int(_arg(argv, "--passes", len(PASSES))),
                  rebake="--bake" in argv, textured="--untextured" not in argv)
    print("M4 TEXEL", json.dumps(texel))
    m = measure()
    m.pop("tris_per_object")
    m.pop("seams")
    m["fit"] = fitted.report()
    print("M4 BUILD", json.dumps(m, indent=1))
    sc = bpy.context.scene
    if "--clearance" in argv:
        for name in VARIANTS:
            run_clearance(name, _arg(argv, "--clearance-out"))
        show_variant(variant)
    if "--variant-review" in argv:
        variant_review(sc, _arg(argv, "--variant-review"), variant, show_options)
    if "--options" in argv:
        show_options(*variants.offered(FITTED, variant))
    if "--closeups" in argv:
        closeups(sc, _arg(argv, "--closeups"))
        show_options(*(set(FITTED) - {"Mag_CMag"} | {"Mag_STANAG_Window"}))
        closeups(sc, _arg(argv, "--closeups"), WINDOW_SHOTS)
        show_options(*FITTED)
        REVIEW.views(sc, _arg(argv, "--closeups"))
        REVIEW.cleanup()
    if "--shots" in argv:
        REVIEW.shots(sc, _arg(argv, "--shots"))
        REVIEW.cleanup()
    if "--review" in argv:
        run_review(_arg(argv, "--review"))
        REVIEW.cleanup()
    if "--studio" in argv:
        studio.run(_arg(argv, "--studio"), show_options, STUDIO_FITTED, magazine_shots,
                   preview_layout)
    if "--live" in argv:
        def shots(d):
            REVIEW.shots(sc, d)
            studio.run(d, show_options, STUDIO_FITTED, magazine_shots, preview_layout)

        laid_out = []

        def layout():
            REVIEW.cleanup()
            laid_out.append(preview_layout())
        moved = live_images()
        live.publish(frame.WEAPON, _arg(argv, "--live"), shots, layout)
        laid_out[0]()
        for img, path in moved:
            img.filepath = path
    show_options()
    if "--out" in argv or "--live" not in argv:
        live.save(out)
    if "--master" in argv:
        bpy.ops.wm.save_as_mainfile(filepath=MASTER, compress=True, copy=True)


main()
