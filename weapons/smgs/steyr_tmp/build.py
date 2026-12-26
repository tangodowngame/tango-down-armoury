import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

import outdir
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from tmp import action, barrel, body, frame, markings, options, review, shading, texsets
from magazines import ak_marks, tmp_30
from magazines import shading as magazine_shading


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources()))
    for module in (body, barrel, action, options):
        module.build()
    tmp_30.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material)
    shading.set_properties()
    magazine_shading.set_properties()
    kit.show(frame.OPTIONS, False)
    bpy.context.view_layer.update()


def texture():
    return kit.texture(texsets.TEXSETS, None, True, None, shading.names() + magazine_shading.names(), markings.names() + ak_marks.images() + tmp_30.images(), apart=True)


def measure(gun):
    def bounds(name):
        return kit.bounds_of([bpy.data.objects[name]])
    lo, hi = gun.bounds()
    tube, barrel_, box, magazine = (bounds(n) for n in ("TMP_Jacket", "TMP_Barrel", "TMP_Body", "TMPMAG_Mag30"))
    sleeve, can = bounds("TMP_Sleeve"), bounds("TMP_Suppressor")
    return {
        "overall_mm": mm(hi.y - lo.y), "barrel_mm": mm(barrel_[1].y - barrel_[0].y), "tube_mm": mm(tube[1].x - tube[0].x),
        "muzzle_inside_tube_mm": mm(barrel_[0].y - tube[0].y),
        "width_mm": mm(hi.x - lo.x), "body_width_mm": mm(box[1].x - box[0].x), "height_mm": mm(hi.z - lo.z),
        "with_sleeve_mm": mm(hi.y - sleeve[0].y), "with_suppressor_mm": mm(hi.y - can[0].y),
        "suppressor_mm": [mm(can[1].y - can[0].y), mm(can[1].x - can[0].x)],
        "magazine_mm": [mm(magazine[1].y - magazine[0].y), mm(magazine[1].x - magazine[0].x), mm(magazine[1].z - magazine[0].z)],
        "published": {"overall_mm": 282, "barrel_mm": 130, "with_sleeve_mm": 322},
        **gun.tris(), "option_tris": {n: kit.tris(bpy.data.objects["TMP_" + n]) for n in ("Sleeve", "Suppressor")},
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (0.75, -0.62, 0.30), 50),
    "studio_right": (review.THREEQ[0], (-0.75, -0.62, 0.30), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO, live.out(frame.WEAPON, "blockout", "steyr_tmp_blockout.blend"),
          outdir.master("steyr_tmp_master.blend"))

if __name__ == "__main__":
    GUN.main()
