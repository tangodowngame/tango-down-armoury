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

from magazines import pkm_100
from magazines import shading as magazine_shading
from pkm import barrel, cover, frame, furniture, markings, receiver, review, shading, texsets

PARTS = (receiver, cover, barrel, furniture)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    pkm_100.place(frame.BOX, frame.BOX_AT, mat("BoxOlive"), mat("Canvas"), mat("LinkSteel"), mat("Brass"), mat("Copper"),
                  belt_collection=frame.BELT)
    shading.set_properties()
    magazine_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_TriggerHousing": (markings.on_side, markings.BOOST),
              frame.PREFIX + "_FeedCover": (markings.on_crown, markings.BOOST),
              frame.PREFIX + "_RearSightLeaf": (markings.on_crown, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names(),
                       markings.names())


def measure(gun):
    lo, hi = gun.bounds()
    names = [frame.PREFIX + "_" + n for n in ("Barrel", "FlashHider")]
    blo, bhi = kit.bounds_of([bpy.data.objects[n] for n in names])
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y), "muzzle_y_mm": mm(lo.y), "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 1192, "barrel_mm": 645}, **gun.tris(),
    }


Y, Z = frame.K.Y, frame.K.Z
STUDIO = {
    "studio_three_quarter": ((0.0, Y(900), Z(150)), (-1.16, -1.02, 0.50), 50),
    "studio_receiver": ((0.0, Y(760), Z(110)), (-0.36, -0.16, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "pkm_blockout.blend"), outdir.master("pkm_master.blend"))

if __name__ == "__main__":
    GUN.main()
