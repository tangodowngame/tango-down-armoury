import math
import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"),
                 os.path.join(REPO, "weapons", "attachments")]

import outdir
from attachments import shading as attachment_shading
from magazines import shading as magazine_shading
from magazines import ump45_25
from ump import barrel, frame, lower, markings, options, receiver, review, shading, sights, stock, texsets
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

PARTS = (receiver, barrel, sights, lower, stock, options)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(),
                         attachment_shading.sources()))
    for module in PARTS:
        module.build()
    mat = magazine_shading.material
    ump45_25.place("Mag_25", frame.MAG_CATCH, frame.MAG_TILT, mat("UMPPolymer"), mat("Brass"),
                   mat("Copper"))
    shading.set_properties()
    magazine_shading.set_properties()
    attachment_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {"UMP45_" + n: (markings.on_markings, markings.BOOST)
              for n in ("Receiver", "TriggerHousing")}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def folded_length():
    """Muzzle to rearmost point with the stock turned on its hinge."""
    ob = bpy.data.objects["UMP45_Stock"]
    was = ob.matrix_world.copy()
    ob.matrix_world = was @ Matrix.Rotation(math.radians(stock.FOLD_DEGREES), 4, "Z")
    bpy.context.view_layer.update()
    lo, hi = GUN.bounds()
    ob.matrix_world = was
    bpy.context.view_layer.update()
    return hi.y - lo.y


def measure(gun):
    lo, hi = gun.bounds()
    blo, bhi = kit.bounds_of([bpy.data.objects["UMP45_Barrel"]])
    total = gun.tris()
    extra = [ob for name in frame.OPTIONS for ob in bpy.data.collections[name].objects]
    return {
        "overall_mm": mm(hi.y - lo.y),
        "folded_mm": mm(folded_length()),
        "height_mm": mm(hi.z - lo.z),
        "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(bhi.y - blo.y),
        "sight_radius_mm": mm(sights.Y(sights.LEAF_COLS[0]) - sights.POST_Y),
        "m68_axis_over_iron_line_mm": mm(options.SIGHT_Z - frame.Z(sights.LINE_ROW)),
        "bore_z_mm": mm(frame.BORE_Z),
        "published": {"overall_mm": 690, "folded_mm": 450, "barrel_mm": 200},
        **total,
        "option_tris": kit.all_tris(dict.fromkeys(extra)),
    }


T = (0.0, frame.Y(760), frame.Z(210))
STUDIO = {
    "studio_three_quarter": (T, (0.62, -0.68, 0.30), 50),
    "studio_three_quarter_right": (T, (-0.62, -0.68, 0.30), 50),
    "studio_rear": (T, (0.60, 0.70, 0.36), 50),
    "studio_rear_right": (T, (-0.60, 0.70, 0.36), 50),
    "studio_receiver": ((0.0, frame.Y(900), frame.Z(180)), (0.26, -0.10, 0.07), 50),
    "studio_receiver_right": ((0.0, frame.Y(900), frame.Z(180)), (-0.26, -0.10, 0.07), 50),
    "studio_grip": ((0.0, frame.Y(700), frame.Z(300)), (-0.26, 0.05, 0.03), 50),
    "studio_muzzle": ((0.0, frame.Y(1370), frame.Z(140)), (0.17, -0.20, 0.07), 50),
    "studio_stock": ((0.0, frame.Y(330), frame.Z(180)), (0.34, 0.28, 0.12), 50),
    "studio_hinge": ((0.0, frame.Y(580), frame.Z(120)), (-0.20, 0.10, 0.08), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "ump45_blockout.blend"),
          outdir.master("ump45_master.blend"))

if __name__ == "__main__":
    GUN.main()
