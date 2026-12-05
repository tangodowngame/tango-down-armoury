import math
import os

import bpy
from mathutils import Matrix, Vector

from . import frame, k_foregrip, k_plain, k_receiver, pdw_stock, review, sd_suppressor
from .frame import Y, Z, mm

JOINS = {
    "pdw": [
        ("front_sight", (0.0, k_receiver.BLOCK_REAR_Y, Z(40)), (0.16, -0.12, 0.08), 70),
        ("hand_stop", (0.0, k_foregrip.BLOCK_FRONT_Y, k_foregrip.SLEEVE_BOTTOM),
         (0.18, -0.14, -0.06), 60),
        ("foregrip", (0.0, k_foregrip.GRIP_Y, k_foregrip.SLEEVE_BOTTOM - mm(30)),
         (0.22, 0.05, -0.05), 55),
        ("muzzle", (0.0, k_receiver.MUZZLE_Y, frame.BORE_Z), (0.10, -0.16, 0.06), 70),
        ("well", (0.0, Y(260), Z(120)), (0.20, -0.05, -0.08), 55),
        ("cap_housing", (0.0, pdw_stock.CAP_FRONT_Y, Z(110)), (0.16, 0.10, -0.06), 60),
        ("hinge", pdw_stock.HINGE, (-0.14, 0.10, 0.10), 70),
        ("hinge_below", pdw_stock.HINGE, (-0.10, 0.05, -0.16), 70),
        ("butt", (0.0, pdw_stock.BUTT_Y - mm(40), Z(150)), (0.30, 0.20, 0.10), 50),
        ("slot", (mm(10), k_receiver.HANDLE_ORIGIN[1] + mm(25), frame.TUBE_Z),
         (0.14, -0.04, 0.10), 70),
    ],
    "sd6": [
        ("muzzle", (0.0, sd_suppressor.MUZZLE_Y, frame.BORE_Z), (0.14, -0.20, 0.08), 60),
        ("front_sight", (0.0, Y(48), Z(50)), (0.16, -0.14, 0.08), 70),
        ("guard_nose", (0.0, Y(57), frame.BORE_Z), (0.12, -0.16, -0.06), 60),
        ("guard_rear", (0.0, Y(229), frame.BORE_Z), (0.18, 0.12, -0.04), 60),
        ("handle", (mm(15), Y(120), frame.TUBE_Z), (0.12, -0.04, 0.12), 70),
        ("well", (0.0, Y(260), Z(120)), (0.20, -0.05, -0.08), 55),
        ("pictograms", (mm(15), Y(345), Z(118)), (0.22, 0.0, 0.02), 70),
        ("stock", (0.0, Y(450), Z(90)), (0.22, 0.16, 0.08), 55),
    ],
}
JOINS["sd5"] = [j for j in JOINS["sd6"] if j[0] in ("muzzle", "guard_rear", "stock")]
JOINS["k"] = [j for j in JOINS["pdw"] if j[0] in ("front_sight", "hand_stop", "well", "slot")] + [
    ("muzzle", (0.0, k_plain.MUZZLE_Y, frame.BORE_Z), (0.10, -0.16, 0.06), 70),
    ("muzzle_side", (0.0, k_plain.MUZZLE_Y + mm(15), frame.BORE_Z), (0.22, 0.0, 0.0), 70),
    ("cap_housing", (0.0, pdw_stock.CAP_FRONT_Y, Z(110)), (0.16, 0.10, -0.06), 60),
    ("loop", k_plain.SLING, (0.12, 0.10, 0.06), 70),
    ("loop_right", k_plain.SLING, (-0.12, 0.10, 0.04), 70),
    ("loop_above", k_plain.SLING, (0.03, 0.06, 0.16), 70),
]


def _ortho(scene, out, tag, lo, hi):
    review._setup(scene)
    c = (lo + hi) / 2
    length = (hi.y - lo.y) * 1.08
    w, h = 1600, int(1600 * (hi.z - lo.z + 0.06) / length)
    views = (("left", (1.0, c.y, c.z), (90, 0, 90), length, (w, h)),
             ("right", (-1.0, c.y, c.z), (90, 0, -90), length, (w, h)),
             ("top", (0.0, c.y, 1.0), (0, 0, 90), length,
              (w, int(1600 * (hi.x - lo.x + 0.08) / length))),
             ("front", (0.0, -1.5, c.z), (90, 0, 0), (hi.z - lo.z) * 1.15, (900, 900)),
             ("rear", (0.0, 1.5, c.z), (90, 0, 180), (hi.z - lo.z) * 1.15, (900, 900)))
    files = []
    for name, loc, rot, scale, (rw, rh) in views:
        loc = (loc[0], loc[1], loc[2]) if name not in ("front", "rear") else (c.x, loc[1], c.z)
        review._camera(scene, loc, rot, ortho=scale)
        files.append(os.path.join(out, f"{tag}_{name}.png"))
        review._render(scene, files[-1], rw, rh)
    return files


def run(out, show_variant, variant_objects):
    os.makedirs(out, exist_ok=True)
    scene = bpy.context.scene
    files = []
    for name in ("pdw", "k", "sd6", "sd5"):
        show_variant(name)
        bpy.context.view_layer.update()
        obs = variant_objects(name)
        pts = [ob.matrix_world @ v.co for ob in obs for v in ob.data.vertices]
        lo, hi = Vector(map(min, *pts)), Vector(map(max, *pts))
        files += _ortho(scene, out, name, lo, hi)
        review._lit(scene)
        c = (lo + hi) / 2
        files.append(review._look(scene, os.path.join(out, f"{name}_threequarter.png"),
                                  c, (0.75, -0.75, 0.45), lens=55, w=1600, h=900))
        files.append(review._look(scene, os.path.join(out, f"{name}_threequarter_right.png"),
                                  c, (-0.75, 0.6, 0.35), lens=55, w=1600, h=900))
        for join, target, offset, lens in JOINS[name]:
            files.append(review._look(scene, os.path.join(out, f"{name}_join_{join}.png"),
                                      target, offset, lens=lens, w=1200, h=900))
    files += _folded(scene, out, show_variant, variant_objects)
    show_variant(None)
    files += _options(scene, out)
    return files


def _shown(names, hidden):
    for col in bpy.data.collections:
        if col.name in names:
            col.hide_render = col.hide_viewport = False
        elif col.name in hidden:
            col.hide_render = col.hide_viewport = True
    bpy.context.view_layer.update()


OPTION_SHOTS = [
    ("a5_endcap", ("Stock_Slide",), ("Stock_Fixed",), (0.0, Y(440), Z(80)),
     (-0.16, 0.14, 0.10), 60),
    ("a5_endcap_below", ("Stock_Slide",), ("Stock_Fixed",), (0.0, Y(440), Z(100)),
     (0.14, 0.12, -0.12), 60),
    ("a5_butt", ("Stock_Slide",), ("Stock_Fixed",), (0.0, Y(660), Z(105)),
     (0.22, 0.20, 0.06), 55),
    ("a5_butt_side", ("Stock_Slide",), ("Stock_Fixed",), (0.0, Y(640), Z(105)),
     (0.35, 0.0, 0.0), 55),
    ("mag_window", ("Mag_Window",), ("Mag_30",), (0.0, Y(235), Z(200)), (0.30, -0.06, 0.0),
     55),
    ("mag_window_close", ("Mag_Window",), ("Mag_30",), (0.0, Y(240), Z(190)),
     (0.12, -0.04, 0.03), 60),
    ("torch", ("Handguard_Light",), (), (0.0, Y(30), Z(103)), (0.10, -0.10, -0.03), 70),
]


def _options(scene, out):
    review._lit(scene)
    files = []
    guard = bpy.data.objects["MP5_Handguard"]
    for name, shown, hidden, target, offset, lens in OPTION_SHOTS:
        _shown(shown, hidden)
        guard.hide_render = "Handguard_Light" in shown
        files.append(review._look(scene, os.path.join(out, f"part_{name}.png"), target, offset,
                                  lens=lens, w=1200, h=900))
        _shown(hidden, shown)
    guard.hide_render = False
    return files


def _folded(scene, out, show_variant, variant_objects):
    show_variant("pdw")
    stock = bpy.data.objects["MP5K_StockPDW"]
    saved = stock.matrix_basis.copy()
    stock.matrix_basis = saved @ Matrix.Rotation(math.radians(180), 4, "Z")
    bpy.context.view_layer.update()
    obs = variant_objects("pdw")
    pts = [ob.matrix_world @ v.co for ob in obs for v in ob.data.vertices]
    lo, hi = Vector(map(min, *pts)), Vector(map(max, *pts))
    files = _ortho(scene, out, "pdw_folded", lo, hi)
    review._lit(scene)
    files.append(review._look(scene, os.path.join(out, "pdw_folded_threequarter_right.png"),
                              (lo + hi) / 2, (-0.6, 0.45, 0.3), lens=55, w=1600, h=900))
    m = lambda v: round(v * 1000, 1)
    print("folded: overall %.1f mm, width %.1f mm" % (m(hi.y - lo.y), m(hi.x - lo.x)))
    stock.matrix_basis = saved
    bpy.context.view_layer.update()
    return files
