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

from tec9 import action, frame, lower, markings, receiver, review, shading, texsets
from magazines import ak_marks, tec9_32
from magazines import shading as magazine_shading


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in (lower, receiver, action):
        module.build()
    tec9_32.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material)
    magazine_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    return kit.texture(texsets.TEXSETS, None, True, None, shading.names() + magazine_shading.names(), markings.names() + ak_marks.images(), apart=True)


def measure(gun):
    def bounds(name):
        return kit.bounds_of([bpy.data.objects[name]])
    lo, hi = gun.bounds()
    barrel, tube, magazine = bounds("TEC9_Barrel"), bounds("TEC9_Receiver"), bounds("TEC9MAG_Mag32")
    return {
        "overall_mm": mm(hi.y - lo.y), "barrel_mm": mm(barrel[1].y - barrel[0].y),
        "tube_mm": mm(tube[1].x - tube[0].x), "width_mm": mm(hi.x - lo.x), "height_mm": mm(hi.z - lo.z),
        "magazine_mm": [mm(magazine[1].y - magazine[0].y), mm(magazine[1].x - magazine[0].x), mm(magazine[1].z - magazine[0].z)],
        "published": {"overall_mm": 317, "barrel_mm": 127},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (0.75, -0.62, 0.30), 50),
    "studio_right": (review.THREEQ[0], (-0.75, -0.62, 0.30), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO, live.out(frame.WEAPON, "blockout", "tec_9_blockout.blend"),
          outdir.master("tec_9_master.blend"))

if __name__ == "__main__":
    GUN.main()
