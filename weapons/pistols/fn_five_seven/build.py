import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path[1:1] = [os.path.join(REPO, "lib")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from five_seven import action, barrel, frame, magazine, markings, receiver, review, shading, slide, texsets

PARTS = (receiver, slide, barrel, action, magazine)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    for module in PARTS:
        module.build()
    shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    return kit.texture(texsets.TEXSETS, texsets.BOOSTS, True, None, shading.names(), markings.names(), apart=True)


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
        "slide_width_mm": mm(size("Slide").x),
        "frame_width_mm": mm(size("Frame").x),
        "published": {"overall_mm": 208, "barrel_mm": 122, "height_mm": 137, "width_mm": 36},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(250), frame.Z(170)), (0.42, -0.34, 0.19), 50),
    "studio_right": ((0.0, frame.Y(250), frame.Z(170)), (-0.42, -0.34, 0.19), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "fn_five_seven_blockout.blend"), outdir.master("fn_five_seven_master.blend"))

if __name__ == "__main__":
    GUN.main()
