import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from mac10 import action, barrel, frame, markings, receiver, review, shading, sights, stock, suppressor, texsets
from magazines import ak_marks, mac10_30
from magazines import shading as magazine_shading

PARTS = (receiver, sights, action, barrel, stock, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    mac10_30.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material)
    shading.set_properties()
    magazine_shading.set_properties()
    kit.show([frame.SUPPRESSOR], False)
    bpy.context.view_layer.update()


def texture():
    return kit.texture(texsets.TEXSETS, None, True, None, shading.names() + magazine_shading.names(), markings.names() + ak_marks.images(), apart=True)


def measure(gun):
    def bounds(*names):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n] for n in names])
    lo, hi = gun.bounds()
    box = bounds("Lower")
    can = bounds("Suppressor")
    out = frame.PIN[1] + stock.reach()  # the butt opened but the rods still in
    return {
        "stock_folded_mm": mm(hi.y - lo.y),
        "without_stock_mm": mm(box[1].y - lo.y),
        "opened_rods_in_mm": mm(out - lo.y),
        "slide_for_548_mm": mm(frame.EXTENDED - (out - lo.y)),
        "suppressed_folded_mm": mm(hi.y - can[0].y),
        "suppressor_mm": [mm(can[1].y - can[0].y), mm(can[1].x - can[0].x)],
        "width_mm": mm(hi.x - lo.x), "receiver_width_mm": mm(box[1].x - box[0].x),
        "height_mm": mm(hi.z - lo.z),
        "barrel_mm": mm(bounds("Barrel")[1].y - bounds("Barrel")[0].y),
        "published": {"without_stock_mm": 269, "stock_folded_mm": 295, "extended_mm": 548, "suppressed_mm": 545, "barrel_mm": 146, "width_mm": 50},
        **gun.tris(), "suppressor_tris": kit.tris(bpy.data.objects[frame.PREFIX + "_Suppressor"]),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (0.75, -0.62, 0.30), 50),
    "studio_right": (review.THREEQ[0], (-0.75, -0.62, 0.30), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (frame.SUPPRESSOR,), STUDIO, live.out(frame.WEAPON, "blockout", "mac_10_blockout.blend"),
          outdir.master("mac_10_master.blend"))

if __name__ == "__main__":
    GUN.main()
