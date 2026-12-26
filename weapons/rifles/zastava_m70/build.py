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

from m70 import barrel, controls, frame, furniture, markings, receiver, review, shading, sights, stock, texsets
from magazines import ak762
from magazines import shading as magazine_shading

PARTS = (receiver, controls, barrel, sights, furniture, stock)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    ak762.place(Matrix.Translation(frame.MAG_AT), mat("AKEnamel"), mat("SteelCase"), mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    deep = {"Receiver": frame.mm(17.0), "TopCover": frame.mm(16.8), "BoltCarrier": frame.mm(13.0)}
    boosts = {frame.PREFIX + "_" + part: (markings.on_stamps(part, x), markings.BOOST) for part, x in deep.items()}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names(),
                       markings.names())


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    blo, bhi = span("Barrel")
    rlo, rhi = span("Rivets")
    notch = span("RearSightNotch")[1].y
    return {
        "overall_mm": mm(hi.y - lo.y), "folded_mm": mm(span("Receiver")[1].y - lo.y), "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x), "barrel_mm": mm(bhi.y - frame.Y(frame.CROWN)),
        "receiver_width_mm": mm(rhi.x - rlo.x), "sight_radius_mm": mm(notch - frame.FRONT_SIGHT_Y),
        "published": {"overall_mm": 890, "barrel_mm": 415},
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.2, -1.0, 0.55), 50),
    "studio_receiver": ((0.0, frame.Y(400), frame.Z(110)), (-0.42, -0.14, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "m70_blockout.blend"), outdir.master("zastava_m70_master.blend"))

if __name__ == "__main__":
    GUN.main()
