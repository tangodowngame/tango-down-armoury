"""The Model 733's front end: a thin 11.5 inch barrel and the short round handguard, in the carbine's
place. The sight block is the M4A1's own."""
import math

import bmesh
from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import part

from . import frame, m16_barrel, m16_handguard, m16a2_copies, reuse, variants
from .frame import mm

COLLECTION = "Base_M733"
SHIFT = variants.VARIANTS["M733"]["muzzle_shift"]
END_Y = mm(-498.5) + SHIFT
BARREL_R = mm(8.2)
TUBE_END_Y = mm(-334.0)
BORE_DEPTH = mm(51.0)
PARTED = mm(-337.0)    # inside the sight block's collar, which is solid
SEGS = 28
GUARD = m16_handguard.Guard(mm(-175.6), mm(-325.6), (mm(27.5), mm(25.2)), (mm(2.4), mm(3.0)), 11,
                            mm(12.2), 6, (mm(27.0), mm(24.0)))


def _barrel(bm):
    b, y = m16_barrel, m16_barrel.REAR_Y

    def at(v):
        return y - v
    mesh.lathe(bm, [(0, b.CHAMBER_R), (at(mm(-205)), b.CHAMBER_R), (at(mm(-226)), BARREL_R),
                    (at(PARTED + mm(1.5)), BARREL_R)], (0, y, frame.BORE_Z), (0, -1, 0), 16)
    mesh.lathe(bm, [(at(PARTED), BARREL_R),
                    (at(END_Y + mm(0.3)), BARREL_R), (at(END_Y), BARREL_R - mm(0.3)),
                    (at(END_Y), b.BORE_R), (at(END_Y + BORE_DEPTH), b.BORE_R)],
               (0, y, frame.BORE_Z), (0, -1, 0), SEGS)
    for f in bm.faces:
        if all(math.hypot(v.co.x, v.co.z - frame.BORE_Z) < b.BORE_R + mm(0.05) for v in f.verts):
            f.material_index = 1
    mesh.cylinder(bm, (0, y, b.TUBE_Z), (0, TUBE_END_Y, b.TUBE_Z), mm(2.3), 10)
    b._extension(bm)


def covered(face):
    """The barrel behind the sight block, which only the handguard's vents show."""
    return face.calc_center_median().y > PARTED + mm(1.0)


def _hider(bm):
    """The rifle's flash hider, its tucked collar taken further in to clear the thinner barrel."""
    m16_barrel._hider(bm)
    front, r_in, _ = m16_barrel.HIDER_COLLAR
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.z - frame.BORE_Z)
        if v.co.y > front and mm(5) < r < r_in + mm(0.1):
            v.co.x *= mm(6.6) / r
            v.co.z = frame.BORE_Z + (v.co.z - frame.BORE_Z) * mm(6.6) / r


def _cap(bm):
    m16_barrel._cap(bm)
    m16a2_copies._cap(bm)


def build():
    b = reuse.smooth(part("M733_Barrel", COLLECTION, _barrel, ["M4_Parkerised", "M4_Bore"]))
    reuse.smooth(reuse.copy("M4_FlashHider", "M733_FlashHider", COLLECTION,
                            Vector((0.0, SHIFT, 0.0)), b, _hider))
    reuse.smooth(reuse.copy("M4_HandguardCap", "M733_HandguardCap", COLLECTION, parent=b, edit=_cap))
    for name, up in (("M733_HandguardTop", 1), ("M733_HandguardBottom", -1)):
        h = part(name, COLLECTION, m16_handguard.half(up, GUARD), ["M4_Polymer", "M4_Steel"])
        reuse.smooth(h, 30.0)
    return b
