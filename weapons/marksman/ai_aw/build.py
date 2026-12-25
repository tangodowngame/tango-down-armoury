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
from attachments.day_scope import DAY56
from aw import action, barrel, frame, magazine, markings, review, shading, stock, texsets

PARTS = (action, barrel, stock, magazine)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    DAY56.place(frame.SCOPE, frame.PREFIX, frame.SCOPE_AT)
    shading.set_properties()
    attachment_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    blo, bhi = span("Barrel")
    slo, shi = span("Stock")
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y), "muzzle_y_mm": mm(lo.y), "bore_z_mm": mm(frame.BORE_Z),
        "stock_width_mm": mm(shi.x - slo.x),
        "scope_axis_above_bore_mm": mm(frame.RAIL_TOP - frame.BORE_Z) + DAY56.height,
        "scope_length_mm": DAY56.front + DAY56.rear,
        "published": {"overall_mm": 1180, "barrel_mm": 660},
        "scope_tris": sum(kit.all_tris(list(bpy.data.collections[frame.SCOPE].objects)).values()),
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.6, -1.35, 0.7), 50),
    "studio_receiver": ((0.0, frame.Y(540), frame.Z(170)), (-0.42, -0.18, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "aw_blockout.blend"),
          outdir.master("ai_awp_master.blend"))

if __name__ == "__main__":
    GUN.main()
