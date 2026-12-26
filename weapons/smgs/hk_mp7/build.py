import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"), os.path.join(REPO, "weapons", "attachments")]

import outdir
from attachments import shading as attachment_shading
from magazines import mp7_46x30
from magazines import shading as magazine_shading
from mp7 import controls, frame, front, markings, options, receiver, review, shading, sights, slim, stock, texsets
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

PARTS = (receiver, front, sights, stock, controls, options)
BEVELLED = ("Receiver", "Strips", "SlingLoops", "Bolt", "FrontCap", "FrontGrip", "FrontSight", "RearSight", "FrontSightLeaf", "RearSightLeaf", "EndCap",
            "Buffer", "StockRelease", "Stock", "CockingHandle", "Trigger", "SelectorLeft", "SelectorRight", "MagCatch")


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    slim.join_flat("Rail", 0.4)
    for name in ("Receiver", "Stock", "FrontGrip", "EndCap", "BoltCatch"):
        slim.join_flat(name, 1.5)
    slim.split("Stock", (439.6, 468.0, 496.4), (1290, 1370))
    slim.split("Receiver", (593.6,), (905, 960))
    slim.slim(BEVELLED, never=("StockRelease", "MagCatch", "Buffer", "SlingLoops"), plain=receiver.PLAIN)
    for magazine, collection in zip(mp7_46x30.MAGAZINES, (frame.MAG, frame.MAG_20)):
        magazine.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material, collection)
    shading.set_properties()
    magazine_shading.set_properties()
    attachment_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    texel = kit.texture(texsets.TEXSETS, {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}, True, None,
                        shading.names() + magazine_shading.names() + attachment_shading.names(),
                        markings.names() + magazine_shading.images() + attachment_shading.images())
    for magazine in mp7_46x30.MAGAZINES:
        magazine.translucent()
    return texel


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    blo, bhi = span("Barrel")
    foot = span("Receiver")[0].z
    extra = [ob for name in frame.OPTIONS for ob in bpy.data.collections[name].objects]
    return {
        "overall_mm": mm(hi.y - lo.y), "stock_out_mm": mm(hi.y - lo.y + frame.STOCK_TRAVEL), "width_mm": mm(hi.x - lo.x), "barrel_mm": mm(bhi.y - blo.y),
        "rail_to_grip_foot_mm": mm(frame.RAIL_TOP - foot), "height_mm": mm(hi.z - lo.z),
        "published_mp7a1": {"overall_mm": 415, "stock_out_mm": 638, "barrel_mm": 180, "width_mm": 51, "height_mm": 169.5},
        **gun.tris(),
        "option_tris": kit.all_tris(dict.fromkeys(extra)),
    }


T = (0.0, frame.Y(700), frame.Z(300))
STUDIO = {
    "studio_three_quarter": (T, (0.45, -0.48, 0.20), 50),
    "studio_right": (T, (-0.45, -0.48, 0.20), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO, live.out(frame.WEAPON, "blockout", "hk_mp7_blockout.blend"),
          outdir.master("hk_mp7_master.blend"), replaces={frame.MAG_20: frame.MAG})

if __name__ == "__main__":
    GUN.main()
