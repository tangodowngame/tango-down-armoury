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

from m92fs import (action, barrel, frame, grips, magazine, markings, receiver, review, shading, slide,
                   texsets)

PARTS = (receiver, grips, slide, barrel, action, magazine)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    for module in PARTS:
        module.build()
    shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    boosts = {"M92FS_Slide": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names(), markings.names())


def measure(gun):
    lo, hi = gun.bounds()
    blo, bhi = kit.bounds_of([bpy.data.objects["M92FS_Barrel"]])
    slo, shi = kit.bounds_of([bpy.data.objects["M92FS_Slide"]])
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y),
        "slide_width_mm": mm(shi.x - slo.x),
        "published": {"overall_mm": 217, "barrel_mm": 125},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(1000), frame.Z(560)), (0.38, -0.30, 0.17), 50),
    "studio_right": ((0.0, frame.Y(1000), frame.Z(560)), (-0.38, -0.30, 0.17), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "beretta_92fs_blockout.blend"),
          outdir.master("beretta_92fs_master.blend"))

if __name__ == "__main__":
    GUN.main()
