import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.join(REPO, "lib"))

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from tt33 import action, barrel, frame, grips, magazine, markings, receiver, review, shading, slide, texsets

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
    def bounds(*names):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n] for n in names])

    def wide(*names):
        lo, hi = bounds(*names)
        return mm(hi.x - lo.x)
    lo, hi = gun.bounds()
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "height_without_ring_mm": mm(hi.z - bounds("Floorplate")[0].z),
        "width_over_controls_mm": mm(hi.x - lo.x),
        "width_over_grips_mm": wide("GripLeft", "GripRight"),
        "barrel_mm": mm(bounds("Barrel")[1].y - bounds("Barrel")[0].y),
        "slide_width_mm": wide("Slide"),
        "frame_width_mm": wide("Frame"),
        "published": {"overall_mm": 195, "barrel_mm": 116, "height_mm": 134},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(1000), frame.Z(600)), (0.38, -0.30, 0.17), 50),
    "studio_right": ((0.0, frame.Y(1000), frame.Z(600)), (-0.38, -0.30, 0.17), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO, live.out(frame.WEAPON, "blockout", "tokarev_tt33_blockout.blend"),
          outdir.master("tokarev_tt33_master.blend"))

if __name__ == "__main__":
    GUN.main()
