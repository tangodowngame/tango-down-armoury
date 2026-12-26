import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from ar70 import (controls, frame, front, furniture, handle, markings, receiver, review, shading,
                  skeleton, texsets)
from magazines import shading as magazine_shading
from magazines import stanag

PARTS = (receiver, controls, handle, front, furniture, skeleton)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    stanag.place(stanag.well_matrix(frame.MAG_CATCH), mat("MagAlu"), mat("Follower"), mat("Brass"), mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Upper": (markings.on_line, 1.6), frame.PREFIX + "_Selector": (markings.on_dial, 2.0)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names(), markings.names())


def measure(gun):
    lo, hi = gun.bounds()

    def ends(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])

    def size(name, axis):
        a, b = ends(name)
        return mm((b - a)[axis])
    options = {ob.name: kit.tris(ob) for col in frame.OPTIONS for ob in bpy.data.collections[col].objects if ob.type == "MESH"}
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": size("Barrel", 1),
        "handguard_mm": [size("Handguard", 0), size("Handguard", 2)],
        "receiver_width_mm": size("Lower", 0),
        "overall_skeleton_mm": mm(ends("SkeletonStock")[1].y - lo.y),
        "published": {"overall_mm": 998, "barrel_mm": 450},
        "option_tris": options, "option_total": sum(options.values()), **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(520), frame.Z(120)), (1.05, -0.95, 0.48), 50),
    "studio_three_quarter_right": ((0.0, frame.Y(520), frame.Z(120)), (-1.05, -0.95, 0.48), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "beretta_ar70_blockout.blend"),
          outdir.master("beretta_ar70_master.blend"), frame.REPLACES)

if __name__ == "__main__":
    GUN.main()
