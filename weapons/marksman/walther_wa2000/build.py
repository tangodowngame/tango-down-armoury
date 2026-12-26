import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"),
                 os.path.join(REPO, "weapons", "attachments")]

import outdir
from mathutils import Matrix
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from attachments import shading as attachment_shading
from magazines import shading as magazine_shading
from magazines import wa2000_6
from wa2000 import action, barrel, butt, controls, frame, markings, receiver, review, scope_mount, shading, texsets, wood

PARTS = (receiver, barrel, action, controls, wood, butt, scope_mount)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    wa2000_6.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material, frame.MAGAZINE)
    shading.set_properties()
    magazine_shading.set_properties()
    attachment_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}
    boosts[frame.PREFIX + "_Safety"] = (lambda face: True, 1.5)
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + magazine_shading.images() + attachment_shading.images())


def measure(gun):
    def span(*names):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n] for n in names])

    scoped, loaded = (list(bpy.data.collections[c].objects) for c in (frame.SCOPE, frame.MAGAZINE))
    lo, hi = kit.bounds_of([ob for ob in gun.meshes() if ob not in scoped])
    tris = gun.tris()
    count = {n: sum(kit.all_tris(obs).values()) for n, obs in (("scope_tris", scoped), ("magazine_tris", loaded))}
    barrel_lo, barrel_hi = span("Barrel")
    receiver_lo, receiver_hi = span("Receiver")
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "height_with_scope_mm": mm(gun.bounds()[1].z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(barrel_hi.y - barrel_lo.y), "receiver_width_mm": mm(receiver_hi.x - receiver_lo.x), "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 905, "barrel_mm": 650},
        **count, "tris_with_magazine": tris["tris_total"] - count["scope_tris"], **tris,
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.35, -1.15, 0.58), 50),
    "studio_receiver": ((0.0, frame.Y(500), frame.Z(200)), (-0.44, -0.18, 0.17), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "walther_wa2000_blockout.blend"),
          outdir.master("walther_wa2000_master.blend"))

if __name__ == "__main__":
    GUN.main()
