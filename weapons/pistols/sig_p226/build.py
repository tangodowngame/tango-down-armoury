import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "attachments")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from attachments import shading as attachment_shading
from p226 import (action, barrel, frame, grips, magazine, markings, receiver, review, shading, slide,
                  suppressor, texsets)

PARTS = (receiver, grips, slide, barrel, action, magazine, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    shading.set_properties()
    attachment_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {"P226_" + n: (markings.on_markings, markings.BOOST) for n in ("Slide", "Frame")}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    lo, hi = gun.bounds()
    blo, bhi = kit.bounds_of([bpy.data.objects["P226_Barrel"]])
    slo, shi = kit.bounds_of([bpy.data.objects["P226_Slide"]])
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y),
        "slide_width_mm": mm(shi.x - slo.x),
        "published": {"overall_mm": 196, "barrel_mm": 112, "height_mm": 140, "width_mm": 38.1},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(620), frame.Z(420)), (0.36, -0.29, 0.16), 50),
    "studio_right": ((0.0, frame.Y(620), frame.Z(420)), (-0.36, -0.29, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (frame.SUPPRESSOR,), STUDIO,
          live.out(frame.WEAPON, "blockout", "sig_p226_blockout.blend"), outdir.master("sig_p226_master.blend"))

if __name__ == "__main__":
    GUN.main()
