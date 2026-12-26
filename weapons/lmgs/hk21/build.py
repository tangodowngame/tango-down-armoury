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

from hk21 import barrel, feed, frame, front, lower, markings, receiver, review, shading, sights, stock, texsets
from magazines import hk21_100
from magazines import shading as magazine_shading

PARTS = (receiver, front, barrel, feed, lower, sights, stock)


class BeltGun(Gun):
    """The loose belt takes the place of the box and its belt together."""

    def show_options(self, *names):
        super().show_options(*names)
        kit.show([frame.BOX, frame.BELT], frame.LOOSE not in names)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    hk21_100.place(Matrix.Translation(frame.BOX_AT), magazine_shading.material, collection=frame.BOX, belt_collection=frame.BELT, loose_collection=frame.LOOSE)
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_TriggerHousing": (markings.on_fire, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names(), markings.names() + magazine_shading.images())


def measure(gun):
    lo, hi = gun.bounds()
    blo, bhi = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_Barrel"]])
    loose = bpy.data.collections[frame.LOOSE].objects
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x), "barrel_mm": mm(bhi.y - blo.y),
        "published": {"overall_mm": 1140, "barrel_mm": 560}, **gun.tris(), "option_tris": kit.all_tris(loose),
    }


MIDDLE = (0.0, frame.Y(1950), frame.Z(520))
STUDIO = {
    "studio_three_quarter": (MIDDLE, (1.30, -1.10, 0.48), 50),
    "studio_right": (MIDDLE, (-1.30, -1.10, 0.48), 50),
}
GUN = BeltGun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO, live.out(frame.WEAPON, "blockout", "hk21_blockout.blend"),
              outdir.master("hk21_master.blend"))

if __name__ == "__main__":
    GUN.main()
