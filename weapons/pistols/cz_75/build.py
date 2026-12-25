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

from cz75 import (action, barrel, frame, grips, magazine, markings, receiver, review, shading, slide,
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
    grips = [bpy.data.objects[frame.PREFIX + "_" + n].matrix_world @ v.co
             for n in ("GripLeft", "GripRight") for v in bpy.data.objects[frame.PREFIX + "_" + n].data.vertices]
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_over_controls_mm": mm(hi.x - lo.x),
        "width_over_grips_mm": mm(max(p.x for p in grips) - min(p.x for p in grips)),
        "barrel_mm": mm(frame.BARREL),
        "slide_width_mm": mm(size("Slide").x),
        "frame_width_mm": mm(size("Frame").x),
        "published": {"overall_mm": 206.3, "barrel_mm": 120, "height_mm": 138, "width_mm": 32.6},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(1000), frame.Z(620)), (0.38, -0.30, 0.17), 50),
    "studio_right": ((0.0, frame.Y(1000), frame.Z(620)), (-0.38, -0.30, 0.17), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "cz_75_blockout.blend"),
          outdir.master("cz_75_master.blend"))

if __name__ == "__main__":
    GUN.main()
