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
from magazines import sg550_30
from magazines import shading as magazine_shading
from sg552 import (frame, front, lower, markings, receiver, review, shading, sights, stock,
                   suppressor, texsets)

PARTS = (receiver, lower, sights, front, stock, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    sg550_30.place(sg550_30.COLLECTION, frame.MAG_CATCH, mat("SG550Smoke"), mat("UMPPolymer"),
                   mat("Brass"), mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_LowerReceiver": (markings.on_markings, markings.BOOST)}
    texel = kit.texture(texsets.TEXSETS, boosts, True, None,
                        shading.names() + magazine_shading.names() + attachment_shading.names(),
                        markings.names() + attachment_shading.images())
    sg550_30.translucent(bpy.data.objects["SG550MAG_Mag30"])
    return texel


def measure(gun):
    lo, hi = gun.bounds()
    options = [ob for col in frame.OPTIONS for ob in bpy.data.collections[col].objects if ob.type == "MESH"]
    short, long = (kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n]]) for n in ("Barrel", "FlashHider551"))
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(short[1].y - short[0].y), "overall_551_mm": mm(hi.y - long[0].y),
        "barrel_551_with_hider_mm": mm(frame.BREECH_Y - long[0].y),
        "published": {"overall_mm": 733, "barrel_mm": 227, "overall_551_mm": 833, "barrel_551_mm": 363.5},
        "options": kit.all_tris(options), **gun.tris(),
    }


Y, Z = frame.Y, frame.Z
STUDIO = {
    "studio_three_quarter": ((0.0, Y(700), Z(150)), (-1.02, -0.90, 0.46), 50),
    "studio_receiver": ((0.0, Y(620), Z(110)), (-0.32, -0.14, 0.12), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "sig_sg552_blockout.blend"),
          outdir.master("sig_sg552_master.blend"), replaces=frame.REPLACES)

if __name__ == "__main__":
    GUN.main()
