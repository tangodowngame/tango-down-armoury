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

from l85a1 import (barrel, controls, frame, furniture, irons, markings, receiver, review, shading,
                   susat, texsets)
from magazines import shading as magazine_shading
from magazines import stanag

PARTS = (receiver, furniture, barrel, controls, irons, susat)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    stanag.place(stanag.well_matrix(frame.MAG_CATCH), mat("MagAlu"), mat("Follower"), mat("Brass"), mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Lower": (markings.on_serial, 1.6),
              frame.PREFIX + "_Handguard": (markings.on_guard_line, 1.8)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names(), markings.names())


def measure(gun):
    lo, hi = gun.bounds()

    def ends(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])

    def size(name, axis):
        a, b = ends(name)
        return mm((b - a)[axis])
    options = {ob.name: kit.tris(ob) for col in frame.OPTIONS
               for ob in bpy.data.collections[col].objects if ob.type == "MESH"}
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_with_hider_mm": mm(ends("Barrel")[1].y - ends("FlashHider")[0].y),
        "hider_diameter_mm": size("FlashHider", 0),
        "handguard_width_mm": size("Handguard", 0),
        "receiver_width_mm": size("Upper", 0),
        "sight_radius_mm": mm(irons.REAR_Y - frame.Y(1452)),
        "published": {"overall_mm": 785, "barrel_mm": 518},
        "option_tris": options,
        "option_total": sum(options.values()),
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(1000), frame.Z(300)), (0.86, -0.76, 0.40), 50),
    "studio_three_quarter_right": ((0.0, frame.Y(1000), frame.Z(300)), (-0.86, -0.76, 0.40), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "l85a1_blockout.blend"),
          outdir.master("l85a1_master.blend"), frame.REPLACES)

if __name__ == "__main__":
    GUN.main()
