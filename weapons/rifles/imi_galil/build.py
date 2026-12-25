import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"),
                 os.path.join(REPO, "weapons", "attachments")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from attachments import shading as attachment_shading
from galil import (controls, frame, front, markings, receiver, review, shading, sights, stock,
                   suppressor, texsets)
from magazines import galil_35
from magazines import shading as magazine_shading

PARTS = (receiver, controls, sights, stock, front, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    galil_35.place(galil_35.COLLECTION, frame.MAG_AT, mat("GalilSteel"), mat("Brass"), mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    short, long = span("Barrel"), span("BarrelARM")
    folded = 2 * frame.HINGE[1] - span("StockButt")[1].y
    ends = [2 * frame.HINGE[1] - span(n)[0].y for n in ("Stock", "StockTubes")] + [span(n)[1].y for n in ("StockHinge", "HingePin")]
    fronts = {tag: sum(kit.all_tris(list(bpy.data.collections[tag].objects)).values()) for tag in (frame.FRONT_SAR, frame.FRONT_ARM)}
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "folded_mm": mm(max(ends) - min(lo.y, folded)), "barrel_mm": mm(short[1].y - short[0].y), "barrel_arm_mm": mm(long[1].y - long[0].y),
        "overall_arm_mm": mm(hi.y - span("FlashHiderARM")[0].y),
        "published": {"overall_mm": 850, "folded_mm": 614, "barrel_mm": 332, "barrel_arm_mm": 460},
        "fronts": fronts, **gun.tris(),
    }


Y, Z = frame.Y, frame.Z
STUDIO = {
    "studio_three_quarter": ((0.0, Y(500), Z(120)), (-1.15, -0.95, 0.50), 50),
    "studio_receiver": ((0.0, Y(460), Z(85)), (-0.40, -0.14, 0.15), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "imi_galil_blockout.blend"),
          outdir.master("imi_galil_master.blend"), replaces=frame.REPLACES)

if __name__ == "__main__":
    GUN.main()
