import os

from magazines import ak_options
from weapon_kit import live
from weapon_kit.frame import RightFrame

from . import studied

WEAPON = "akm"
OUT = live.out(WEAPON)
REFERENCE = os.path.join(OUT, "refs", "akm_right.png")
LEFT_REFERENCE = os.path.join(OUT, "refs", "akm_left.png")
SOURCE = os.path.join(live.main_tree(), "refs", "akm", "images",
                      "wp-01-AKM-automatkarbin-Ryssland-7-62x39mm-Arm-museum-bothsides-no.png")
REF_W, REF_H = 1280, 380
MUZZLE_COL, BUTT_COL = 1245.5, 38.0
OVERALL = 0.880

GRIP_COL, GRIP_ROW = 395.0, 142.0

FRAME = RightFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, BUTT_COL, OVERALL, GRIP_COL, GRIP_ROW)
MM_PER_PX = FRAME.mm_per_px
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BUTT_Y = Y(BUTT_COL)
BORE_Z = Z(89.5)
RECEIVER_REAR_Y = Y(362)
RECEIVER_FRONT_Y = Y(710)
RECEIVER_HALF = mm(studied.RECEIVER_HALF)
COVER_HALF = mm(studied.COVER_HALF)
SIGHT_BLOCK_FRONT_Y = Y(772)
GAS_Z = Z(57.5)
GAS_R = mm(9.6)
CROWN_Y = Y(1215)
BRAKE_REAR_Y = Y(1200)
BOLT_FACE_Y = Y(673)

MAG_CATCH = (0.0, Y(562), Z(137))
MAG_TILT = 0.0

SEAMS = {
    "receiver to stock, tang": (0.0, RECEIVER_REAR_Y, Z(110)),
    "receiver to barrel, front trunnion": (0.0, RECEIVER_FRONT_Y, BORE_Z),
    "rear sight block to gas tube and upper handguard": (0.0, SIGHT_BLOCK_FRONT_Y, GAS_Z),
    "barrel to muzzle device, thread": (0.0, BRAKE_REAR_Y, BORE_Z),
    "receiver to grip, grip screw": (0.0, Y(GRIP_COL), Z(GRIP_ROW)),
    "magazine catch": MAG_CATCH,
}

VARIANT_COLLECTIONS = {
    "AKM": ("Top_AKM", "Front_AKM", "Furniture_AKM", "Stock_AKM", "Mag_AK762"),
    "AK74": ("Top_AKM", "Front_AK74", "Furniture_AK74", "Stock_AK74", "Mag_AK545"),
    "AKS74U": ("Top_AKS74U", "Front_AKS74U", "Furniture_AKS74U", "Stock_AKS74U",
               "Mag_AK545"),
}
OPTIONS = tuple(o.collection for o in ak_options.OPTIONS)
COLLECTIONS = (("Base",)
               + tuple(dict.fromkeys(c for cols in VARIANT_COLLECTIONS.values() for c in cols))
               + OPTIONS + ("Cutters",))


def variant_collections(name):
    return ("Base",) + VARIANT_COLLECTIONS[name]
ROOT = "akm_master"


def make_reference(force=False):
    if not force and os.path.exists(REFERENCE) and os.path.exists(LEFT_REFERENCE):
        return
    import bpy
    import numpy as np
    img = bpy.data.images.load(SOURCE, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    a = a.reshape(h, w, 4)[::-1]
    os.makedirs(os.path.dirname(REFERENCE), exist_ok=True)
    for path, (r0, r1) in ((REFERENCE, (20, 400)), (LEFT_REFERENCE, (400, 790))):
        crop = a[r0:r1].copy()
        crop[crop[..., 3] < 0.9, :3] = 1.0
        crop[..., 3] = 1.0
        out = bpy.data.images.new("ref", w, r1 - r0, alpha=True)
        out.pixels.foreach_set(crop[::-1].ravel())
        out.filepath_raw = path
        out.file_format = "PNG"
        out.save()
        bpy.data.images.remove(out)
