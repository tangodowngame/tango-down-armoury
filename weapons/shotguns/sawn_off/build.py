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

from izh43 import action, barrels, frame, furniture, markings, review, shading, texsets


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, shading.sources)
    action.build()
    furniture.build(barrels.build())
    shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    return kit.texture(texsets.TEXSETS, {frame.PREFIX + "_Action": (markings.on_sides, markings.BOOST)}, True, None, shading.names(), markings.names(),
                       apart=True)


def measure(gun):
    lo, hi = gun.bounds()

    def span(name, axis):
        a, b = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
        return mm(b[axis] - a[axis])
    return {"overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x), "barrels_mm": mm(frame.BARREL),
            "barrels_width_mm": span("Barrels", 0), "action_width_mm": span("Action", 0), "handle_width_mm": span("Handle", 0),
            "bore_mm": mm(2 * barrels.BORE), "published": {"barrels_whole_mm": [720, 725]}, **gun.tris()}


STUDIO = {"studio_right": (review.MID, (-0.62, -0.60, 0.34), 50), "studio_left": (review.MID, (0.62, -0.60, 0.34), 50)}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO, live.out(frame.WEAPON, "blockout", "sawn_off_blockout.blend"),
          outdir.master("sawn_off_master.blend"))

if __name__ == "__main__":
    GUN.main()
