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
from attachments.scope_3x9 import SCOPE
from m21 import action, barrel, controls, frame, magazine, markings, paint, review, scope_mount, shading, sights, stock, suppressor, texsets

PARTS = (stock, action, barrel, controls, sights, magazine, scope_mount, suppressor)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), attachment_shading.sources()))
    for module in PARTS:
        module.build()
    shading.set_properties()
    attachment_shading.set_properties()
    bpy.data.objects[frame.PREFIX + "_Mag20"]["rub"] = 0.7
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}
    texel = kit.texture(texsets.TEXSETS, boosts, True, paint.recolour, shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images())
    argv = sys.argv
    paint.wear(texsets.TEXSETS, argv[argv.index("--finish") + 1] if "--finish" in argv else "walnut")
    return texel


def measure(gun):
    def span(*names):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n] for n in names])

    scoped = list(bpy.data.collections[frame.SCOPE].objects)
    plain = [ob for ob in gun.meshes() if ob not in scoped]
    lo, hi = kit.bounds_of(plain)
    barrel_lo, barrel_hi = span("Barrel")
    stock_lo, stock_hi = span("Stock")
    peep, blade = span("RearAperture")[1].y, frame.Y(4466)
    slo, shi = kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + SCOPE.name]])
    tris = gun.tris()
    scope_tris = sum(kit.all_tris(scoped).values())
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "barrel_mm": mm(barrel_hi.y - barrel_lo.y), "sight_radius_mm": mm(peep - blade), "stock_width_mm": mm(stock_hi.x - stock_lo.x),
        "bore_z_mm": mm(frame.BORE_Z), "muzzle_y_mm": mm(lo.y),
        "scope_length_mm": mm(shi.y - slo.y), "scope_axis_above_bore_mm": mm(frame.SCOPE_AT[2] - frame.BORE_Z) + SCOPE.height,
        "published": {"overall_mm": [1126, 1118], "barrel_mm": [559, 560], "sight_radius_mm": 679.5},
        "scope_tris": scope_tris, "tris_without_scope": tris["tris_total"] - scope_tris, **tris,
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.6, -1.35, 0.7), 50),
    "studio_receiver": ((0.0, frame.Y(1850), frame.Z(170)), (-0.42, -0.18, 0.16), 50),
}


class M21(Gun):
    """The silencer goes on where the flash hider and front sight were."""

    def show_options(self, *names):
        super().show_options(*names)
        suppressor.fit(frame.SUPPRESSOR in names)


GUN = M21(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "m21_blockout.blend"),
          outdir.master("m21_sws_master.blend"))

if __name__ == "__main__":
    GUN.main()
