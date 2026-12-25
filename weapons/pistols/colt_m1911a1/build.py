import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from m1911a1 import (action, barrel, frame, grips, magazine, markings, receiver, review, shading, slide,
                     texsets)

PARTS = (receiver, grips, slide, barrel, action, magazine)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    for module in PARTS:
        module.build()
    shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    return kit.texture(texsets.TEXSETS, None, True, None, shading.names(), markings.names(), apart=True)


def measure(gun):
    def size(name):
        lo, hi = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
        return hi - lo
    lo, hi = gun.bounds()
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(size("Barrel").y),
        "slide_mm": mm(size("Slide").y),
        "slide_width_mm": mm(size("Slide").x),
        "frame_width_mm": mm(size("Frame").x),
        "published": {"overall_mm": 216, "barrel_mm": 127},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(1000), frame.Z(560)), (0.38, -0.30, 0.17), 50),
    "studio_right": ((0.0, frame.Y(1000), frame.Z(560)), (-0.38, -0.30, 0.17), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "colt_m1911a1_blockout.blend"),
          outdir.master("colt_m1911a1_master.blend"))

if __name__ == "__main__":
    GUN.main()
