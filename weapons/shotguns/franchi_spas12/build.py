import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(1, os.path.join(REPO, "lib"))

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import mm
from weapon_kit.shotgun import ShotgunGun

from spas12 import (barrel, forend, frame, markings, receiver, review, shading, shield, stock,
                    texsets)

PARTS = (receiver, barrel, shield, forend, stock)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    for module in PARTS:
        module.build()
    shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {"SPAS12_Receiver": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names(), markings.names())


def _span(*names):
    lo, hi = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n] for n in names])
    return hi - lo


def measure(gun):
    lo, hi = gun.bounds()
    dy = lambda a, b: mm(a - b)
    grip = kit.bounds_of([bpy.data.objects["SPAS12_Grip"], bpy.data.objects["SPAS12_GripFittings"]])
    return {
        "overall_mm": mm(hi.y - lo.y),
        "folded_to_grip_mm": dy(grip[1].y, lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(_span("Barrel").y),
        "receiver_mm": [mm(v) for v in _span("Receiver")],
        "shield_mm": [mm(v) for v in _span("HeatShield")],
        "stroke_mm": mm(frame.STROKE),
        "muzzle_y_mm": mm(lo.y),
        "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 1041, "folded_mm": 820, "barrel_mm": 546},
        **gun.tris(),
    }


Y, Z = frame.Y, frame.Z
MID = (0.0, Y(600), Z(95))
STUDIO = {
    "studio_three_quarter": (MID, (0.93, -0.93, 0.44), 47),
    "studio_three_quarter_right": (MID, (-0.93, -0.93, 0.44), 47),
    "studio_rear": (MID, (-0.88, 1.0, 0.49), 47),
    "studio_under": (MID, (-0.84, -0.84, -0.72), 47),
    "studio_receiver": ((0.0, Y(510), Z(75)), (-0.34, -0.10, 0.12), 45),
    "studio_receiver_left": ((0.0, Y(480), Z(80)), (0.38, -0.10, 0.12), 45),
    "studio_loading": ((0.0, Y(520), Z(104)), (-0.09, -0.07, -0.26), 45),
    "studio_forend": ((0.0, Y(830), Z(85)), (-0.40, -0.20, 0.08), 45),
    "studio_muzzle": ((0.0, Y(1090), Z(70)), (-0.20, -0.26, 0.09), 45),
    "studio_grip": ((0.0, Y(350), Z(130)), (-0.36, 0.14, 0.04), 45),
    "studio_stock": ((0.0, Y(150), Z(150)), (-0.45, 0.32, 0.18), 45),
}
GUN = ShotgunGun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (frame.FIXED,), STUDIO,
                 live.out(frame.WEAPON, "blockout", "spas12_blockout.blend"),
                 outdir.master("spas12_master.blend"), replaces={frame.FIXED: frame.FOLDING})

if __name__ == "__main__":
    GUN.main()
