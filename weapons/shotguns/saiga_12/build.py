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

from magazines import saiga12_8
from magazines import shading as magazine_shading
from saiga12k import action, barrel, controls, frame, furniture, markings, receiver, review, shading, sights, stock, texsets

PARTS = (receiver, action, controls, barrel, sights, furniture, stock)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    saiga12_8.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material)
    shading.set_properties()
    magazine_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    deep = {"Receiver": frame.mm(16.8), "TopCover": frame.mm(17.0), "BoltCarrier": frame.mm(14.4)}
    boosts = {frame.PREFIX + "_" + part: (markings.on_stamps(part, x), markings.BOOST) for part, x in deep.items()}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names(), markings.names() + magazine_shading.images())


def measure(gun):
    lo, hi = gun.bounds()

    def span(name, prefix=frame.PREFIX):
        return kit.bounds_of([bpy.data.objects[prefix + "_" + name]])
    blo, bhi = span("Barrel")
    return {
        "overall_mm": mm(hi.y - lo.y), "folded_mm": mm(span("StockHinge")[1].y - lo.y), "height_mm": mm(hi.z - lo.z),
        "height_without_magazine_mm": mm(hi.z - span("Grip")[0].z), "width_mm": mm(hi.x - lo.x), "barrel_mm": mm(bhi.y - blo.y),
        "sight_radius_mm": mm(frame.REAR_SIGHT[0] - frame.FRONT_SIGHT[0]),
        "published": {"overall_mm": 910, "folded_mm": 670, "barrel_mm": 430, "height_mm": 190},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.2, -1.0, 0.55), 50),
    "studio_receiver": ((0.0, frame.Y(740), frame.Z(110)), (-0.42, -0.14, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO, live.out(frame.WEAPON, "blockout", "saiga_12_blockout.blend"),
          outdir.master("saiga_12_master.blend"))

if __name__ == "__main__":
    GUN.main()
