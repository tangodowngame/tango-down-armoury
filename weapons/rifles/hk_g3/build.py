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
from magazines import g3_20
from magazines import shading as magazine_shading
from g3 import (barrel, frame, furniture, lower, markings, receiver, review, scope, shading,
                sights, stock_slide, suppressor, texsets)

PARTS = (receiver, barrel, sights, lower, furniture, stock_slide, scope, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    g3_20.place(g3_20.COLLECTION, frame.MAG_CATCH, frame.MAG_TILT, mat("MagSteel"), mat("Brass"),
                mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {n: (markings.on_markings, markings.BOOST)
              for n in ("G3A3_Receiver", "G3A3_TriggerHousing")}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names()
                       + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    lo, hi = gun.bounds()
    blo, bhi = kit.bounds_of([bpy.data.objects["G3A3_Barrel"]])
    hlo, hhi = kit.bounds_of([bpy.data.objects["G3A3_FlashHider"]])
    _, stock_hi = kit.bounds_of([bpy.data.objects["G3A3_SlideStock"]])
    options = [ob for col in (frame.STOCK_SLIDE, frame.SCOPE)
               for ob in bpy.data.collections[col].objects if ob.type == "MESH"]
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y),
        "hider_diameter_mm": mm(hhi.x - hlo.x),
        "hider_length_mm": mm(hhi.y - hlo.y),
        "sight_radius_mm": mm(sights.APERTURE_Y - frame.FRONT_POST_Y),
        "muzzle_y_mm": mm(lo.y),
        "bore_z_mm": mm(frame.BORE_Z),
        "slide_extended_mm": mm(stock_hi.y - lo.y),
        "collapsed_mm": mm(stock_hi.y - stock_slide.TRAVEL - lo.y),
        "option_tris": kit.all_tris(options),
        "published": {"overall_mm": 1025, "collapsed_mm": 840, "barrel_mm": 450,
                      "sight_radius_mm": 572, "height_mm": 220, "width_mm": 45,
                      "hider_diameter_mm": 22},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(1000), frame.Z(170)), (0.85, -0.75, 0.40), 50),
    "studio_three_quarter_right": ((0.0, frame.Y(1000), frame.Z(170)), (-0.85, -0.75, 0.40), 50),
    "studio_receiver": ((0.0, frame.Y(1230), frame.Z(150)), (0.32, -0.14, 0.12), 50),
    "studio_receiver_right": ((0.0, frame.Y(1180), frame.Z(140)), (-0.32, -0.14, 0.12), 50),
    "studio_grip": ((0.0, frame.Y(1330), frame.Z(260)), (0.26, -0.08, 0.02), 50),
    "studio_muzzle": ((0.0, frame.Y(170), frame.Z(110)), (0.17, -0.20, 0.07), 50),
    "studio_stock": ((0.0, frame.Y(1800), frame.Z(200)), (0.30, 0.26, 0.10), 50),
    "studio_markings": ((frame.WELL_HALF, frame.Y(1180), frame.Z(195)), (0.20, 0.0, 0.03), 50),
}


GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "g3_blockout.blend"), outdir.master("g3_master.blend"),
          replaces={frame.STOCK_SLIDE: frame.STOCK_FIXED})

if __name__ == "__main__":
    GUN.main()
