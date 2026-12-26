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
from attachments.scope_10x import SCOPE
from m24 import action, barrel, butt, frame, markings, metal, review, shading, stock, texsets

PARTS = (stock, butt, action, barrel, metal)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    SCOPE.place(frame.SCOPE, frame.PREFIX, frame.SCOPE_AT)
    shading.set_properties()
    attachment_shading.set_properties()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())


def measure(gun):
    def span(*names):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n] for n in names])

    scoped = list(bpy.data.collections[frame.SCOPE].objects)
    lo, hi = kit.bounds_of([ob for ob in gun.meshes() if ob not in scoped])
    top = gun.bounds()[1]
    stock_lo, stock_hi = span("Stock")
    scope_lo, scope_hi = span(SCOPE.name)
    tris = gun.tris()
    scope_tris = sum(kit.all_tris(scoped).values())
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "height_with_scope_mm": mm(top.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(frame.BREECH_Y - span("Barrel")[0].y), "stock_width_mm": mm(stock_hi.x - stock_lo.x), "bore_z_mm": mm(frame.BORE_Z),
        "scope_length_mm": mm(scope_hi.y - scope_lo.y), "scope_axis_above_bore_mm": mm(frame.SCOPE_AT[2] - frame.BORE_Z) + SCOPE.height,
        "published": {"overall_mm": 1092, "barrel_mm": 610},
        "scope_tris": scope_tris, "tris_without_scope": tris["tris_total"] - scope_tris, **tris,
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.5, -1.25, 0.7), 50),
    "studio_receiver": ((0.0, frame.Y(590), frame.Z(140)), (-0.42, -0.18, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, (), STUDIO,
          live.out(frame.WEAPON, "blockout", "m24_blockout.blend"),
          outdir.master("m24_sws_master.blend"))

if __name__ == "__main__":
    GUN.main()
