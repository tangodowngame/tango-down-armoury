import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(HERE, "..", "..", "..", "lib"))

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from rpg7 import (frame, furniture, markings, optic, review, rocket, shading, sights, texsets,
                  trigger, tube)

PARTS = (tube, furniture, trigger, sights, rocket, optic)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    for module in PARTS:
        module.build()
    shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    # the liner shows only down the bore
    boosts = {"RPG7V_TriggerHousing": (markings.on_markings, markings.BOOST),
              "RPG7V_TubeLiner": (lambda face: True, 0.35)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names(), markings.names())


def measure(gun):
    launcher = [ob for ob in bpy.data.collections["Base"].objects if ob.type == "MESH"]
    lo, hi = kit.bounds_of(launcher)
    rlo, rhi = kit.bounds_of([bpy.data.objects["RPG7V_PG7V"]])
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "bore_mm": mm(2 * frame.BORE_R),
        "loaded_mm": mm(hi.y - rlo.y),
        "rocket_mm": mm(rhi.y - rlo.y),
        "warhead_diameter_mm": mm(rhi.x - rlo.x),
        "published": {"overall_mm": 950, "warhead_diameter_mm": 85},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (1.55, -1.45, 0.75), 50),
    "studio_rear": ((0.0, frame.Y(1150), frame.Z(150)), (1.10, 1.45, 0.55), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (frame.PGO7,), STUDIO,
          live.out(frame.WEAPON, "blockout", "rpg7_blockout.blend"),
          outdir.master("rpg_7_master.blend"))

if __name__ == "__main__":
    GUN.main()
