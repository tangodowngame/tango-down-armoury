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

from attachments import shading as attachment_shading
from magazines import g36_30
from magazines import shading as magazine_shading
from g36 import (frame, front, handle, lower, markings, receiver, review, shading, stock,
                 suppressor, texsets)

PARTS = (receiver, lower, front, handle, stock, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    g36_30.place(g36_30.COLLECTION, frame.MAG_CATCH, mat("G36Smoke"), mat("UMPPolymer"),
                 mat("Brass"), mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_" + n: (markings.on_markings, markings.BOOST)
              for n in ("Receiver", "TriggerHousing")}
    texel = kit.texture(texsets.TEXSETS, boosts, True, None,
                        shading.names() + magazine_shading.names() + attachment_shading.names(),
                        markings.names() + attachment_shading.images())
    g36_30.translucent(bpy.data.objects["G36MAG_Mag30"])
    return texel


def measure(gun):
    lo, hi = gun.bounds()

    def length(name):
        a, b = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
        return mm(b.y - a.y)
    _, short_hi = kit.bounds_of([bpy.data.objects["G36_ButtPadC"]])
    options = [ob for col in frame.OPTIONS for ob in bpy.data.collections[col].objects
               if ob.type == "MESH"]
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": length("Barrel"), "short_barrel_mm": length("BarrelC"),
        "short_overall_mm": mm(short_hi.y - frame.MUZZLE_C),
        "muzzle_y_mm": mm(lo.y), "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 860, "barrel_mm": 318, "short_overall_mm": 720,
                      "short_barrel_mm": 228, "width_mm": 64, "height_mm": 320},
        "options": kit.all_tris(options), **gun.tris(),
    }


Y, Z = frame.K.Y, frame.K.Z
STUDIO = {
    "studio_three_quarter": ((0.0, Y(1650), Z(480)), (1.02, -0.90, 0.46), 50),
    "studio_receiver": ((0.0, Y(1950), Z(450)), (0.32, -0.14, 0.12), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "g36_blockout.blend"),
          outdir.master("hk_g36_master.blend"), replaces=frame.REPLACES)

if __name__ == "__main__":
    GUN.main()
