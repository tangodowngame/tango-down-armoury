import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path[1:1] = [os.path.join(REPO, "lib"), os.path.join(REPO, "weapons", "magazines")]

from magazines import fal20
from magazines import shading as magazine_shading
from weapon_kit import build as kit
from weapon_kit import live, scene
from weapon_kit import studio
from weapon_kit.review import Review

from fal import (barrel, carry_handle, folder, forend, frame, grip, inferred,
                 receiver, shading, stock, texsets)
from weapon_kit import review as kr

Y, Z = frame.Y, frame.Z
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MASTER = os.path.join(REPO, "out", "masters", "fal_master.blend")

MODULES = {
    "receiver": ("FAL_Receiver", "FAL_ReceiverFittings", "FAL_TriggerFrame",
                 "FAL_TriggerGuard"),
    "moving parts": ("FAL_Trigger", "FAL_Selector", "FAL_MagCatch", "FAL_BoltCarrier",
                     "FAL_CockingHandle"),
    "grip": ("FAL_Grip",),
    "butt": ("FAL_Butt",),
    "barrel": ("FAL_Barrel", "FAL_FlashHider", "FAL_FrontSight"),
    "forend": ("FAL_Forend",),
    "magazine": ("FAL20_Mag20", "FAL20_Follower", "FAL20_Rounds"),
    "carry handle": ("FAL_CarryHandle",),
    "folding stock": ("FAL_FolderStock",),
}

OPTIONS = {"Handle_Carry": {"replaces": ()}, "Stock_Folder": {"replaces": ("Stock_Fixed",)}}
SPARES = {"Stock_Folder": (0.0, 0.0, -0.30)}
FOLDER_PICTURE = os.path.join(os.path.dirname(frame.REFERENCE), "imfdb-08-FN-FAL-50-61.jpg")

JOINS = {
    "join_butt_receiver": ((0, Y(497), Z(160)), (-0.18, 0.10, 0.08), 45),
    "join_grip": ((0, Y(600), Z(260)), (0.18, 0.06, -0.12), 45),
    "join_mag_well": ((0, Y(900), Z(240)), (-0.16, -0.10, -0.14), 45),
    "join_forend_ring": ((0, Y(1040), Z(140)), (-0.15, 0.06, 0.07), 50),
    "join_front_sight": ((0, Y(1500), Z(130)), (-0.15, -0.06, 0.07), 50),
    "join_cocking_handle": ((0.02, Y(930), Z(150)), (0.20, -0.04, 0.05), 50),
    "join_ejection_port": ((-0.015, Y(905), Z(120)), (-0.16, -0.05, 0.06), 50),
    "join_selector": ((0.015, Y(720), Z(202)), (0.16, 0.04, 0.03), 50),
    "join_forend_vents": ((0, Y(1340), Z(110)), (-0.18, -0.04, 0.06), 50),
    "join_flash_hider": ((0, Y(1900), Z(148)), (-0.10, -0.06, 0.05), 50),
    "three_quarter": ((0, Y(900), Z(220)), (-0.75, -0.55, 0.40), 50),
    "three_quarter_left": ((0, Y(900), Z(220)), (0.75, 0.55, 0.35), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS,
                threeq=JOINS["three_quarter"], scale=1.0)


def build():
    scene.reset(frame.ROOT, frame.COLLECTIONS,
                lambda: (shading.sources(), magazine_shading.sources()))
    receiver.build()
    grip.build()
    stock.build()
    barrel.build()
    forend.build()
    carry_handle.build()
    folder.build()
    mat = magazine_shading.material
    fal20.place(fal20.well_matrix(frame.MAG_CATCH, frame.MAG_TILT), mat("MagSteel"),
                mat("Follower"), mat("Brass"), mat("Copper"))
    magazine_shading.set_properties()
    show("Handle_Carry")
    bpy.context.view_layer.update()


def texture(rebake=False):
    return kit.texture(texsets.TEXSETS, None, rebake, None,
                       shading.names() + magazine_shading.names(), ())


def studio_shots(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio.setup(sc)
    show("Handle_Carry")
    bpy.context.view_layer.update()
    mid = (0.0, Y(980), Z(200))
    studio.look(sc, os.path.join(out, "studio_right.png"), mid, (-2.0, 0, 0), ortho=1.16,
                w=2000, h=620)
    studio.look(sc, os.path.join(out, "studio_left.png"), mid, (2.0, 0, 0), ortho=1.16,
                w=2000, h=620)
    studio.look(sc, os.path.join(out, "studio_iso.png"), (0.0, Y(900), Z(200)),
                (-0.75, -0.55, 0.40), 50, None, 1600, 1000)
    studio.look(sc, os.path.join(out, "studio_receiver.png"), (0.0, Y(760), Z(170)),
                (-0.30, -0.12, 0.10), 50, None, 1600, 1000)
    studio.look(sc, os.path.join(out, "studio_receiver_left.png"), (0.0, Y(760), Z(170)),
                (0.30, -0.10, 0.10), 50, None, 1600, 1000)
    studio.look(sc, os.path.join(out, "studio_magazine.png"), (0.0, Y(900), Z(300)),
                (-0.25, -0.18, -0.05), 50, None, 1600, 1000)
    show("Handle_Carry", "Stock_Folder")
    bpy.context.view_layer.update()
    studio.look(sc, os.path.join(out, "studio_folder.png"), (0.0, Y(400), Z(220)),
                (-0.45, 0.30, 0.25), 50, None, 1600, 1000)
    show("Handle_Carry")
    studio.cleanup(sc)


def show(*names):
    hidden = set()
    for n, spec in OPTIONS.items():
        if n in names:
            hidden.update(spec["replaces"])
    for n in OPTIONS:
        col = bpy.data.collections[n]
        col.hide_viewport = col.hide_render = n not in names
    for n in ("Stock_Fixed",):
        col = bpy.data.collections[n]
        col.hide_viewport = col.hide_render = n in hidden


def preview_layout():
    for n in OPTIONS:
        col = bpy.data.collections[n]
        col.hide_viewport = col.hide_render = False
    for n in ("Stock_Fixed",):
        col = bpy.data.collections[n]
        col.hide_viewport = col.hide_render = False
    for n, (dx, dy, dz) in SPARES.items():
        for ob in bpy.data.collections[n].objects:
            if ob.parent and ob.parent.name == frame.ROOT:
                ob.location.x += dx
                ob.location.y += dy
                ob.location.z += dz


def folder_review(out):
    import numpy as np
    show("Handle_Carry", "Stock_Folder")
    sc = bpy.context.scene
    kr._setup(sc)
    w, h = 850, 185
    (y0, z0), (y1, z1) = folder.Q(0, 0), folder.Q(3 * w, 3 * h)
    c = ((y0 + y1) / 2, (z0 + z1) / 2)
    from mathutils import Vector
    centre = Vector((0.0, c[0], c[1]))
    kr.camera(sc, centre + Vector((-1.0, 0, 0)), centre, ortho=abs(y1 - y0))
    path = kr.render(sc, os.path.join(out, "folder_right.png"), w * 2, h * 2)
    ren = kr.load(path)
    ref = kr.load(FOLDER_PICTURE)
    ref = np.repeat(np.repeat(ref, 2, axis=0), 2, axis=1)[:ren.shape[0], :ren.shape[1]]
    rm, gm = kr.dark_on_light(ref[..., :3]), ren[..., 3] > 0.5
    over = np.ones(ren.shape[:2] + (3,), np.float32)
    over[rm & gm] = (0.45, 0.45, 0.45)
    over[rm & ~gm] = (0.2, 0.4, 0.95)
    over[~rm & gm] = (0.95, 0.25, 0.2)
    shown = ren[..., :3] * ren[..., 3:4] + (1 - ren[..., 3:4])
    kr.save(os.path.join(out, "folder_vs_picture.png"),
            np.concatenate([ref[..., :3], shown, over], 0))
    kr._setup(sc, transparent=False)
    t = Vector((0.0,) + folder.Q(400, 280))
    kr.camera(sc, t + Vector((-0.45, 0.35, 0.30)), t, lens=50)
    kr.render(sc, os.path.join(out, "folder_threeq.png"), 1400, 900)
    kr.camera(sc, t + Vector((0.0, 0.0, 0.6)), t, ortho=0.45, up=(1, 0, 0))
    kr.render(sc, os.path.join(out, "folder_top.png"), 1200, 700)
    show("Handle_Carry")


def magazine_review(out):
    from mathutils import Vector
    sc = bpy.context.scene
    others = [n for n in frame.COLLECTIONS if n not in ("Mag_Steel20", "Cutters")]
    was = {n: bpy.data.collections[n].hide_render for n in others}
    for n in others:
        bpy.data.collections[n].hide_render = True
    kr._setup(sc, transparent=False)
    t = Vector(frame.MAG_CATCH) + Vector((0.0, -0.04, -0.03))
    kr.camera(sc, t + Vector((-0.20, -0.16, 0.22)), t, lens=50)
    kr.render(sc, os.path.join(out, "magazine_top.png"), 1200, 900)
    kr.camera(sc, t + Vector((-0.4, 0.0, 0.0)), t, ortho=0.17)
    kr.render(sc, os.path.join(out, "magazine_right.png"), 900, 1000)
    for n, h in was.items():
        bpy.data.collections[n].hide_render = h


def folder_overall():
    show("Handle_Carry", "Stock_Folder")
    bpy.context.view_layer.update()
    lo, hi = kit.bounds(["Base", "Stock_Folder", "Mag_Steel20", "Handle_Carry"])
    show("Handle_Carry")
    return round((hi.y - lo.y) * 1000, 1)


def meshes():
    return [ob for ob in bpy.data.objects
            if ob.type == "MESH" and not ob.name.startswith(scene.CUT_PREFIX)]


def measure():
    lo, hi = kit.bounds(["Base", "Stock_Fixed", "Mag_Steel20", "Handle_Carry"])
    tris = {m: sum(kit.tris(bpy.data.objects[n]) for n in names)
            for m, names in MODULES.items()}
    return {
        "overall_mm": round((hi.y - lo.y) * 1000, 1),
        "height_mm": round((hi.z - lo.z) * 1000, 1),
        "width_mm": round((hi.x - lo.x) * 1000, 1),
        "published_overall_mm": 1090.0,
        "barrel_read_mm": round(frame.BARREL_READ * 1000, 1),
        "barrel_to_muzzle_read_mm": round(frame.BARREL_TO_MUZZLE_READ * 1000, 1),
        "sight_radius_read_mm": round(abs(frame.REAR_POST_Y - frame.FRONT_POST_Y) * 1000, 1),
        "published_sight_radius_mm": 553.0,
        "folder_overall_mm": folder_overall(),
        "tris": tris,
        "tris_total": sum(tris.values()),
        "objects": len(meshes()),
    }


def run_review(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    side = REVIEW.side(sc, os.path.join(out, "right.png"))
    score = REVIEW.compare(side, os.path.join(out, "right_vs_picture.png"))
    REVIEW.views(sc, out)
    REVIEW.joins(sc, out)
    REVIEW.shots(sc, out)
    folder_review(out)
    magazine_review(out)
    m = measure()
    m["silhouette"] = score
    with open(os.path.join(out, "measurements.json"), "w") as f:
        json.dump(m, f, indent=1)
    with open(os.path.join(out, "INFERRED.md"), "w") as f:
        f.write(inferred.markdown())
    REVIEW.cleanup()
    print("MEASURE", json.dumps(m))
    return m


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    build()
    if "--bake" in argv:
        texel = texture(rebake=True)
        print("FAL TEXEL", json.dumps(texel))
        show()
        live.save(MASTER)
        print("MASTER", MASTER)
        show("Handle_Carry")
        if "--studio" in argv:
            studio_shots(argv[argv.index("--studio") + 1])
    if "--review" in argv:
        run_review(argv[argv.index("--review") + 1])
    if "--save" in argv:
        for n in list(OPTIONS) + ["Stock_Fixed"]:
            col = bpy.data.collections[n]
            col.hide_viewport = col.hide_render = False
        live.save(argv[argv.index("--save") + 1], absolute=True)
    if "--live" in argv:
        it = argv[argv.index("--live") + 1]
        preview_layout()
        path = live.publish(frame.WEAPON, it,
                            shots=lambda folder: REVIEW.shots(bpy.context.scene, folder),
                            cleanup=REVIEW.cleanup)
        print("PREVIEW", path)
    print("BUILT", ", ".join(sorted(ob.name for ob in meshes())))


main()
