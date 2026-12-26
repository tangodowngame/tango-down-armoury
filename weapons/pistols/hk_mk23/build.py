import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"), os.path.join(REPO, "weapons", "attachments")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from attachments import shading as attachment_shading
from attachments.cans import PistolCan
from mk23 import action, barrel, frame, magazine, markings, receiver, review, shading, slide, suppressor, texsets

PARTS = (receiver, slide, barrel, action, magazine, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    shading.set_properties()
    attachment_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    return kit.texture(texsets.TEXSETS, None, True, None, shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images(), apart=True)


def measure(gun):
    def size(name):
        lo, hi = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
        return hi - lo
    lo, hi = gun.bounds()
    can = bpy.data.objects[suppressor.NAME]
    front = frame.Y(suppressor.REAR_COL) - PistolCan.LENGTH
    return {
        "overall_mm": mm(hi.y - lo.y),
        "overall_suppressed_mm": mm(hi.y - front),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(size("Barrel").y),
        "slide_width_mm": mm(size("Slide").x),
        "frame_width_mm": mm(size("Frame").x),
        "published": {"overall_mm": 245.1, "barrel_mm": 149.1, "height_mm": 150, "width_mm": 39.1},
        "tris_suppressor": kit.tris(can),
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(350), frame.Z(210)), (0.42, -0.34, 0.19), 50),
    "studio_right": ((0.0, frame.Y(350), frame.Z(210)), (-0.42, -0.34, 0.19), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (frame.SUPPRESSOR,), STUDIO,
          live.out(frame.WEAPON, "blockout", "hk_mk23_blockout.blend"), outdir.master("hk_mk23_master.blend"))

if __name__ == "__main__":
    GUN.main()
