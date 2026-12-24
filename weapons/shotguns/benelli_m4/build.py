import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "attachments")]

import outdir
from attachments import shading as attachment_shading
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import mm
from weapon_kit.shotgun import ShotgunGun

from m4s90 import (barrel, forend, frame, markings, receiver, review, shading, sights, stock,
                   texsets)

PARTS = (receiver, barrel, forend, sights, stock)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {"XM1014_Receiver": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def _span(name):
    lo, hi = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    return hi - lo


def _retracted(gun):
    """The gun's length with the stock slid in."""
    ob = bpy.data.objects["XM1014_Stock"]
    out = ob.location.y
    ob.location.y = out - stock.SLIDE
    bpy.context.view_layer.update()
    lo, hi = kit.bounds_of(gun.meshes())
    ob.location.y = out
    bpy.context.view_layer.update()
    return mm(hi.y - lo.y)


def measure(gun):
    lo, hi = kit.bounds_of(gun.meshes())
    return {
        "overall_mm": mm(hi.y - lo.y),
        "retracted_mm": _retracted(gun),
        "slide_mm": mm(stock.SLIDE),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(_span("Barrel").y),
        "receiver_mm": [mm(v) for v in _span("Receiver")],
        "forend_mm": [mm(v) for v in _span("Forend")],
        "muzzle_y_mm": mm(frame.MUZZLE_Y),
        "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 1010, "retracted_mm": 889, "barrel_mm": 470},
        **gun.tris(),
    }


Y, Z = frame.Y, frame.Z
MID = (0.0, Y(1350), Z(200))
STUDIO = {
    "studio_three_quarter": (MID, (0.93, -0.93, 0.44), 47),
    "studio_three_quarter_right": (MID, (-0.93, -0.93, 0.44), 47),
    "studio_rear": (MID, (-0.88, 1.0, 0.49), 47),
    "studio_under": (MID, (-0.84, -0.84, -0.72), 47),
    "studio_receiver": ((0.0, Y(1200), Z(130)), (-0.34, -0.10, 0.12), 45),
    "studio_receiver_left": ((0.0, Y(1200), Z(130)), (0.38, -0.10, 0.12), 45),
    "studio_loading": ((0.0, Y(1250), Z(215)), (-0.09, -0.07, -0.26), 45),
    "studio_forend": ((0.0, Y(1750), Z(170)), (-0.36, -0.18, 0.08), 45),
    "studio_muzzle": ((0.0, Y(2560), Z(130)), (-0.20, -0.24, 0.09), 45),
    "studio_rear_sight": ((0.0, Y(1060), Z(60)), (-0.16, 0.22, 0.14), 45),
    "studio_grip": ((0.0, Y(850), Z(300)), (-0.36, 0.14, 0.04), 45),
    "studio_stock": ((0.0, Y(320), Z(280)), (-0.42, 0.24, 0.14), 45),
}
GUN = ShotgunGun(build, texture, measure, review.REVIEW, frame.COLLECTIONS,
                 (frame.FIXED, frame.M68), STUDIO,
                 live.out(frame.WEAPON, "blockout", "xm1014_blockout.blend"),
                 outdir.master("xm1014_master.blend"),
                 replaces={frame.FIXED: frame.COLLAPSIBLE})

if __name__ == "__main__":
    GUN.main()
