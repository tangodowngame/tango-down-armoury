import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from groza import body, controls, frame, front, furniture, markings, receiver, review, shading, texsets
from magazines import groza_20
from magazines import shading as magazine_shading

PARTS = (receiver, body, controls, front, furniture)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    groza_20.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material, frame.MAG)
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_" + part: (markings.on_stamps(part), markings.BOOST) for part in markings.STAMPS}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names(), markings.names() + magazine_shading.images())


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    barrel_lo, barrel_hi = span("Barrel")
    can_lo, can_hi = span("Suppressor")
    return {
        "overall_mm": mm(hi.y - lo.y), "with_suppressor_mm": mm(hi.y - can_lo.y), "bare_barrel_mm": mm(hi.y - barrel_lo.y), "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x), "barrel_mm": mm(barrel_hi.y - barrel_lo.y), "suppressor_mm": mm(can_hi.y - can_lo.y), "mm_per_px": frame.FRAME.mm_per_px,
        "published": {"overall_mm": 565, "with_suppressor_mm": 720, "bare_barrel_mm": 500, "barrel_mm": 240, "width_mm": 60, "height_mm": "266 or 294"},
        "suppressor_tris": sum(kit.all_tris(list(bpy.data.collections[frame.SUPPRESSOR].objects)).values()),
        "magazine_tris": sum(kit.all_tris(list(bpy.data.collections[frame.MAG].objects)).values()),
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-0.95, -0.80, 0.42), 50),
    "studio_receiver": ((0.0, frame.Y(620), frame.Z(420)), (-0.40, -0.14, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "ots_14_groza_blockout.blend"), outdir.master("ots_14_groza_master.blend"),
          replaces={frame.SUPPRESSOR: frame.FOREGRIP})

if __name__ == "__main__":
    GUN.main()
