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
from attachments.scope_10x import SCOPE
from magazines import m82_10
from magazines import shading as magazine_shading
from m82 import barrel, controls, frame, grip, lower, markings, receiver, review, shading, sights, texsets

PARTS = (receiver, lower, barrel, sights, grip, controls)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    m82_10.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material, frame.MAGAZINE)
    SCOPE.place(frame.SCOPE, frame.PREFIX, frame.SCOPE_AT)
    shading.set_properties()
    magazine_shading.set_properties()
    attachment_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Lower": (markings.on_markings, markings.BOOST)}
    boosts.update({frame.PREFIX + "_" + n: (lambda face: True, 1.6) for n in ("Grip", "MuzzleBrake", "CarryHandleGrip")})
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + magazine_shading.images() + attachment_shading.images())


def measure(gun):
    def span(*names):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n] for n in names])

    scoped, loaded = (list(bpy.data.collections[c].objects) for c in (frame.SCOPE, frame.MAGAZINE))
    lo, hi = kit.bounds_of([ob for ob in gun.meshes() if ob not in scoped])
    tris = gun.tris()
    count = {n: sum(kit.all_tris(obs).values()) for n, obs in (("scope_tris", scoped), ("magazine_tris", loaded))}
    receiver_lo, receiver_hi = span("Receiver")
    brake_lo, brake_hi = span("MuzzleBrake")
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "height_with_scope_mm": mm(gun.bounds()[1].z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(span("Barrel")[1].y - frame.Y(frame.BRAKE_COL)), "receiver_width_mm": mm(receiver_hi.x - receiver_lo.x),
        "brake_mm": [mm(brake_hi[k] - brake_lo[k]) for k in range(3)], "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 1448, "barrel_mm": 737},
        **count, "tris_gun_alone": tris["tris_total"] - sum(count.values()), **tris,
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.9, -1.6, 0.8), 50),
    "studio_receiver": ((0.0, frame.Y(650), frame.Z(180)), (-0.52, -0.22, 0.20), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "barrett_m82_blockout.blend"),
          outdir.master("barrett_m82_master.blend"))

if __name__ == "__main__":
    GUN.main()
