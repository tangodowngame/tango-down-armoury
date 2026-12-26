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
from weapon_kit.val import controls, front, receiver, sizes

from asval import frame, furniture, markings, review, shading, texsets
from attachments import pso1
from attachments import shading as attachment_shading
from magazines import shading as magazine_shading
from magazines import vss_9x39


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources(), attachment_shading.sources()))
    receiver.fit(frame.made, shading.STEEL)
    controls.fit(frame.made, shading.STEEL)
    front.fit(frame.made, shading.STEEL, shading.GLOSS, shading.CHEQUER, shading.PEBBLE)
    furniture.build()
    vss_9x39.MAG20.place(frame.MAG, sizes.MAG_AT, magazine_shading.material)
    x, y, z = sizes.RAIL_AT
    pso1.place(frame.SCOPE, frame.PREFIX, (x + pso1.RAIL_OUT, y, z))
    shading.set_properties()
    magazine_shading.set_properties()
    attachment_shading.set_properties()
    GUN.show_options()
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Receiver": (markings.on_markings, markings.BOOST)}
    return kit.texture(texsets.TEXSETS, boosts, True, None,
                       shading.names() + magazine_shading.names() + attachment_shading.names(),
                       markings.names() + attachment_shading.images(), apart=True)


def measure(gun):
    lo, hi = gun.bounds()

    def span(name):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + name]])
    blo, bhi = span("Barrel")
    clo, chi = span("Suppressor")
    rlo, rhi = span("Receiver")
    return {
        "overall_mm": mm(hi.y - lo.y), "height_mm": mm(hi.z - lo.z), "width_mm": mm(hi.x - lo.x),
        "folded_mm": mm(span("StockBracket")[1].y - lo.y),
        "barrel_mm": mm(bhi.y - blo.y), "suppressor_mm": mm(chi.y - clo.y), "suppressor_across_mm": mm(chi.x - clo.x),
        "receiver_mm": mm(rhi.y - rlo.y),
        "sight_radius_mm": mm(span("RearSightLeaf")[1].y - sizes.Y(front.POST[0])),
        "published": {"overall_mm": 875, "folded_mm": 650, "barrel_mm": 200},
        "scope_tris": sum(kit.all_tris(list(bpy.data.collections[frame.SCOPE].objects)).values()),
        **gun.tris(),
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.15, -0.95, 0.5), 50),
    "studio_receiver": ((0.0, frame.Y(330), frame.Z(60)), (-0.42, -0.14, 0.16), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "as_val_blockout.blend"), outdir.master("as_val_master.blend"))

if __name__ == "__main__":
    GUN.main()
