import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"),
                 os.path.join(REPO, "weapons", "attachments")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from attachments import pso1
from attachments import shading as attachment_shading
from magazines import shading as magazine_shading
from magazines import svd_10
from svd import barrel, controls, frame, furniture, markings, receiver, review, shading, sights, texsets

PARTS = (receiver, controls, barrel, sights, furniture)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    svd_10.place(svd_10.COLLECTION, frame.MAG_AT, mat("SVDSteel"), mat("Brass"), mat("Copper"))
    x = frame.RECEIVER + pso1.RAIL_OUT
    pso1.place(frame.SCOPE, frame.PREFIX, (x, *frame.RAIL_AT[1:]))
    shading.set_properties()
    magazine_shading.set_properties()
    attachment_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    blo, bhi = span("Barrel")
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y), "muzzle_y_mm": mm(lo.y), "bore_z_mm": mm(frame.BORE_Z),
        "scope_axis_above_bore_mm": mm(frame.RAIL_AT[2] + pso1.AXIS_UP - frame.BORE_Z),
        "sight_radius_mm": mm(frame.Y(879) - frame.Y(sights.POST)),
        "published": {"overall_mm": 1225, "barrel_mm": 620},
        "scope_tris": sum(kit.all_tris(list(bpy.data.collections[frame.SCOPE].objects)).values()),
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.6, -1.35, 0.7), 50),
    "studio_receiver": ((0.0, frame.Y(660), frame.Z(170)), (-0.42, -0.18, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "svd_blockout.blend"),
          outdir.master("dragunov_svd_master.blend"))

if __name__ == "__main__":
    GUN.main()
