import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines"), os.path.join(REPO, "weapons", "attachments"),
                 os.path.join(REPO, "weapons", "rifles", "m16_family")]

import outdir
from mathutils import Matrix
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit.gun import Gun, mm

from attachments import shading as attachment_shading
from magazines import shading as magazine_shading
from magazines import sr25_20
from sr25 import barrel, controls, frame, furniture, guard, markings, receiver, review, scope, shading, sights, suppressor, texsets


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS, lambda: (shading.sources(), magazine_shading.sources(), attachment_shading.sources()))
    upper, lower = receiver.build()
    controls.build(upper, lower)
    for module in (guard, barrel, sights, scope, suppressor):
        module.build()
    furniture.build(lower)
    sr25_20.place(Matrix.Translation(frame.MAG_AT), magazine_shading.material, collection=frame.MAGAZINE)
    shading.set_properties()
    magazine_shading.set_properties()
    attachment_shading.set_properties()
    kit.show([frame.SUPPRESSOR], False)
    bpy.context.view_layer.update()


def texture():
    boosts = {frame.PREFIX + "_Lower": (markings.on_well, markings.BOOST), frame.PREFIX + "_Grip": (lambda face: True, 1.25)}
    scope.lend()
    try:
        return kit.texture(texsets.TEXSETS, boosts, True, None, shading.names() + magazine_shading.names() + attachment_shading.names(),
                           markings.names() + magazine_shading.images() + attachment_shading.images(), apart=True)
    finally:
        scope.take_back()


def measure(gun):
    def span(*names):
        return kit.bounds_of([bpy.data.objects[frame.PREFIX + "_" + n] for n in names])

    scoped, loaded, can = (list(bpy.data.collections[c].objects) for c in (frame.SCOPE, frame.MAGAZINE, frame.SUPPRESSOR))
    lo, hi = kit.bounds_of([ob for ob in gun.meshes() if ob not in scoped])
    tris = gun.tris()
    count = {n: sum(kit.all_tris(obs).values()) for n, obs in (("scope_tris", scoped), ("magazine_tris", loaded), ("suppressor_tris", can))}
    wide = {n: mm(span(*parts)[1].x - span(*parts)[0].x) for n, parts in (("upper", ("Upper",)), ("lower", ("Lower",)), ("fore_end", ("CoverLeft", "CoverRight")),
                                                                         ("stock", ("Stock",)), ("grip", ("Grip",)))}
    can_lo, can_hi = kit.bounds_of(can)
    return {
        "overall_mm": mm(hi.y - lo.y), "overall_suppressed_mm": mm(hi.y - can_lo.y), "height_mm": mm(hi.z - lo.z), "height_with_scope_mm": mm(gun.bounds()[1].z - lo.z),
        "width_mm": mm(hi.x - lo.x), "barrel_mm": mm(frame.BOLT_FACE_Y - span("Barrel")[0].y), "suppressor_mm": mm(can_hi.y - can_lo.y), "widths_mm": wide,
        "bore_z_mm": mm(frame.BORE_Z), "mm_per_px": round(frame.FRAME.mm_per_px, 4),
        **count, "tris_with_magazine": tris["tris_total"] - count["scope_tris"], **tris,
    }


STUDIO = {
    "studio_three_quarter": (review.THREEQ[0], (-1.4, -1.2, 0.6), 50),
    "studio_receiver": ((0.0, frame.Y(1750), frame.Z(520)), (-0.46, -0.20, 0.18), 50),
}
GUN = Gun(build, texture, measure, review.REVIEW, frame.COLLECTIONS, frame.OPTIONS, STUDIO,
          live.out(frame.WEAPON, "blockout", "sr_25_blockout.blend"), outdir.master("sr_25_master.blend"))

if __name__ == "__main__":
    GUN.main()
