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

from ak47 import barrel, controls, frame, furniture, markings, receiver, review, shading, texsets
from magazines import ak762, ak_options
from magazines import shading as magazine_shading

PARTS = (receiver, controls, barrel, furniture)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    well = Matrix.Translation(frame.MAG_AT)
    ak762.place(well, mat("AKEnamel"), mat("SteelCase"), mat("Copper"))
    ak_options.BY_SET[texsets.SLAB].place(well, mat)
    shading.set_properties()
    magazine_shading.set_properties()
    kit.show([frame.SLAB], False)
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names(),
                       markings.names())


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    blo, bhi = span("Barrel")
    rlo, rhi = span("Receiver")
    notch = span("RearSightLeaf")[1].y
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - frame.MUZZLE_Y), "receiver_width_mm": mm(rhi.x - rlo.x),
        "sight_radius_mm": mm(notch - frame.FRONT_SIGHT_Y),
        "published": {"overall_mm": 880, "barrel_mm": 415, "sight_radius_mm": 378},
        "slab_magazine_tris": sum(kit.all_tris(list(bpy.data.collections[frame.SLAB].objects)).values()),
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.2, -1.0, 0.55), 50),
    "studio_receiver": ((0.0, frame.Y(840), frame.Z(130)), (-0.42, -0.14, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (frame.SLAB,), STUDIO,
          live.out(frame.WEAPON, "blockout", "ak47_blockout.blend"), outdir.master("ak_47_master.blend"),
          replaces={frame.SLAB: frame.MAG})

if __name__ == "__main__":
    GUN.main()
