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
from magazines import hk33_25
from magazines import shading as magazine_shading
from hk33 import (barrel, frame, furniture, lower, markings, receiver, review, shading, sights,
                  suppressor, texsets)

PARTS = (receiver, barrel, sights, lower, furniture, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    hk33_25.place(hk33_25.COLLECTION, frame.MAG_CATCH, mat("HK33Steel"), mat("Brass"),
                  mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {n: (markings.on_markings, markings.BOOST)
              for n in ("HK33A2_Receiver", "HK33A2_TriggerHousing")}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names()
                       + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    lo, hi = gun.bounds()
    blo, bhi = kit.bounds_of([bpy.data.objects["HK33A2_Barrel"]])
    hlo, hhi = kit.bounds_of([bpy.data.objects["HK33A2_FlashHider"]])
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y),
        "hider_diameter_mm": mm(hhi.x - hlo.x),
        "hider_length_mm": mm(hhi.y - hlo.y),
        "sight_radius_mm": mm(sights.APERTURE_Y - sights.POST_Y),
        "muzzle_y_mm": mm(lo.y),
        "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 920, "barrel_mm": 390},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(430), frame.Z(78)), (1.02, -0.90, 0.46), 50),
    "studio_three_quarter_right": ((0.0, frame.Y(430), frame.Z(78)), (-1.02, -0.90, 0.46), 50),
    "studio_rear": ((0.0, frame.Y(470), frame.Z(78)), (0.85, 1.05, 0.46), 50),
    "studio_receiver": ((0.0, frame.Y(515), frame.Z(74)), (0.32, -0.14, 0.12), 50),
    "studio_receiver_right": ((0.0, frame.Y(495), frame.Z(70)), (-0.32, -0.14, 0.12), 50),
    "studio_grip": ((0.0, frame.Y(550), frame.Z(120)), (0.26, -0.08, 0.02), 50),
    "studio_muzzle": ((0.0, frame.Y(85), frame.Z(55)), (0.17, -0.20, 0.07), 50),
    "studio_stock": ((0.0, frame.Y(745), frame.Z(92)), (0.30, 0.26, 0.10), 50),
    "studio_markings": ((frame.WELL_HALF, frame.Y(500), frame.Z(92)), (0.20, 0.0, 0.03), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (frame.SUPPRESSOR,), STUDIO,
          live.out(frame.WEAPON, "blockout", "hk33_blockout.blend"),
          outdir.master("hk33_master.blend"))

if __name__ == "__main__":
    GUN.main()
