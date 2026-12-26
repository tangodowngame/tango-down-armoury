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
from magazines import shading as magazine_shading
from magazines import vz58_30
from vz58 import (barrel, controls, frame, furniture, markings, receiver, review, shading, sights,
                  stock_v, suppressor, texsets)

PARTS = (receiver, controls, barrel, sights, furniture, stock_v, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    vz58_30.place(frame.MAG, frame.MAG_AT, mat("VZ58Alloy"), mat("SteelCase"), mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_" + n: (markings.on_markings, markings.BOOST) for n in shading.MARKED}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "overall_v_mm": mm(span("FoldingButt")[1].y - lo.y),
        "folded_mm": mm(span("HingeBracket")[1].y - lo.y),
        "barrel_mm": mm(span("Barrel")[1].y - frame.MUZZLE_Y),
        "sight_radius_mm": mm(span("RearSightLeaf")[1].y - frame.FRONT_POST[0]),
        "published": {"overall_mm": 845, "folded_mm": 636, "barrel_mm": 390, "height_mm": 255, "width_mm": 57,
                      "width_folded_mm": 72, "sight_radius_mm": 353},
        "folding_stock_tris": sum(kit.all_tris(list(bpy.data.collections[frame.FOLDING].objects)).values()),
        **gun.tris(),
    }


Y, Z = frame.Y, frame.Z
STUDIO = {
    "studio_three_quarter": ((0.0, Y(1000), Z(200)), (-1.2, -1.0, 0.55), 50),
    "studio_receiver": ((0.0, Y(900), Z(110)), (-0.42, -0.14, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "vz58_blockout.blend"), outdir.master("vz_58_master.blend"),
          replaces=frame.REPLACES)

if __name__ == "__main__":
    GUN.main()
