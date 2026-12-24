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
from magazines import famas_25
from magazines import shading as magazine_shading
from famas import (barrel, controls, frame, grip, guards, lower, m68_sight, markings,
                   review, shading, sights, stock, suppressor, texsets, upper)

PARTS = (upper, lower, grip, stock, barrel, sights, controls, guards, m68_sight, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    famas_25.place(famas_25.COLLECTION, frame.MAG_CATCH, mat("FAMASAlloy"), mat("Brass"),
                   mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {"FAMAS_WellPlate": (markings.on_plate, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    lo, hi = gun.bounds()

    def size(name, axis):
        a, b = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
        return mm((b - a)[axis])
    options = {ob.name: kit.tris(ob) for col in frame.OPTIONS
               for ob in bpy.data.collections[col].objects if ob.type == "MESH"}
    return {
        "overall_mm": mm(hi.y - lo.y),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": size("Barrel", 1),
        "hider_diameter_mm": size("FlashHider", 0),
        "sight_radius_mm": mm(sights.APERTURE_Y - sights.POST_Y),
        "published": {"overall_mm": 757, "barrel_mm": 488},
        "option_tris": options,
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": ((0.0, frame.Y(960), frame.Z(320)), (0.86, -0.76, 0.40), 50),
    "studio_three_quarter_right": ((0.0, frame.Y(960), frame.Z(320)), (-0.86, -0.76, 0.40), 50),
    "studio_rear": ((0.0, frame.Y(900), frame.Z(320)), (-0.76, 0.86, 0.40), 50),
    "studio_handle": ((0.0, frame.Y(1200), frame.Z(170)), (-0.30, -0.16, 0.13), 45),
    "studio_grip": ((0.0, frame.Y(960), frame.Z(430)), (-0.28, -0.08, 0.02), 45),
    "studio_muzzle": ((0.0, frame.Y(1790), frame.Z(275)), (-0.15, -0.19, 0.07), 50),
    "studio_well": ((0.0, frame.Y(540), frame.Z(350)), (-0.28, -0.05, 0.02), 50),
    "studio_stock": ((0.0, frame.Y(220), frame.Z(310)), (-0.28, 0.20, 0.09), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "famas_blockout.blend"),
          outdir.master("famas_master.blend"), frame.REPLACES)

if __name__ == "__main__":
    GUN.main()
