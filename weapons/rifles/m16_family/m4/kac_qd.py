import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import mm

COLLECTION = "Muzzle_KAC_QD"
CAN_LENGTH = mm(165.1)
CAN_R = mm(38.1) / 2
HIDER_LENGTH = mm(47.6)
HIDER_R = mm(21.8) / 2
HIDER_REAR_Y = mm(-499.0)
CAN_REAR_Y = mm(-500.0)
SEGS = 28
CAP = mm(16.5)
BORE_R = mm(7.62) / 2
BORE_DEPTH = mm(14.0)
FLAT = mm(15.5)
VENTS = 6


def _hider(bm):
    prof = [(0, mm(4.0)), (0, mm(10.0)), (mm(1.0), mm(11.4)), (mm(9.0), mm(11.4)),
            (mm(10.0), HIDER_R), (mm(11.0), mm(10.2)), (mm(13.0), mm(10.2)), (mm(14.0), HIDER_R),
            (HIDER_LENGTH - mm(2.5), HIDER_R), (HIDER_LENGTH, mm(9.6)), (HIDER_LENGTH, mm(3.2)),
            (HIDER_LENGTH - mm(6.0), mm(3.2))]
    mesh.lathe(bm, prof, (0.0, HIDER_REAR_Y, frame.BORE_Z), (0, -1, 0), 24)


def _flats(r, a):
    c = abs(math.cos(a))
    return min(r, FLAT / c) if c > 1e-6 else r


def _can(bm):
    L = CAN_LENGTH
    R = CAN_R

    def groove(t):
        return [(t, R), (t + mm(0.5), R - mm(0.6)), (t + mm(1.5), R - mm(0.6)), (t + mm(2.0), R)]

    prof = [(0, mm(12.2)), (0, mm(17.4)), (mm(1.2), mm(18.4)), (mm(21.4), mm(18.4)),
            (mm(22.6), R)]
    prof += groove(mm(27.0)) + groove(mm(33.0)) + groove(L - mm(32.0))
    prof += [(L - CAP + mm(0.2), R), (L - CAP + mm(0.6), mm(18.6)), (L - CAP + mm(0.6),
                                                                    mm(12.2))]
    mesh.lathe(bm, prof, (0.0, CAN_REAR_Y, frame.BORE_Z), (0, -1, 0), SEGS, closed=True)
    n = 48
    rings = []
    for t, k in ((mm(1.6), None), (mm(2.6), 0), (mm(20.0), 0), (mm(21.0), None)):
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            r = mm(18.3) if k is None else (R if i % 2 == 0 else mm(18.45))
            ring.append((r * math.cos(a), CAN_REAR_Y - t, frame.BORE_Z + r * math.sin(a)))
        rings.append(ring)
    mesh.loft(bm, rings, cap=False)
    z = frame.BORE_Z
    mesh.slab(bm, mesh.fillet([(CAN_REAR_Y - mm(3.0), z - mm(4.0)),
                               (CAN_REAR_Y - mm(21.0), z - mm(3.0)),
                               (CAN_REAR_Y - mm(21.0), z + mm(3.0)),
                               (CAN_REAR_Y - mm(3.0), z + mm(4.0))], mm(1.5), 2),
              -CAN_R - mm(2.2), -CAN_R + mm(1.0), mm(0.6))


def _cap(bm):
    L = CAN_LENGTH
    rings = []
    for t, r, flat in ((L - CAP, mm(18.4), False), (L - CAP + mm(1.0), mm(18.8), True),
                       (L - mm(5.0), mm(18.8), True), (L - mm(3.4), mm(17.6), True),
                       (L - mm(1.2), mm(16.2), False), (L, mm(15.0), False),
                       (L, BORE_R + mm(1.2), False), (L - mm(1.2), BORE_R, False),
                       (L - mm(4.0), BORE_R, False), (L - BORE_DEPTH, BORE_R, False)):
        ring = []
        for i in range(SEGS):
            a = 2 * math.pi * i / SEGS
            rr = _flats(r, a) if flat else r
            ring.append((rr * math.cos(a), CAN_REAR_Y - t, frame.BORE_Z + rr * math.sin(a)))
        rings.append(ring)
    mesh.loft(bm, rings)
    front = CAN_REAR_Y - L
    for f in bm.faces:
        if all(v.co.y > front + mm(3.9) and math.hypot(v.co.x, v.co.z - frame.BORE_Z)
               < BORE_R + mm(0.05) for v in f.verts):
            f.material_index = 1


def _vents(bm):
    y = CAN_REAR_Y - CAN_LENGTH
    for k in range(VENTS):
        a = 2 * math.pi * (k + 0.5) / VENTS
        x, z = mm(9.6) * math.cos(a), frame.BORE_Z + mm(9.6) * math.sin(a)
        mesh.cylinder(bm, (x, y - mm(1.0), z), (x, y + mm(3.0), z), mm(1.7), 8)


def build():
    h = part("M4_KACHider", COLLECTION, _hider, "M4_KACBlack",
             origin=(0.0, HIDER_REAR_Y, frame.BORE_Z))
    finish(h, mm(0.3), segments=1, angle=40)
    c = part("M4_KACCan", COLLECTION, _can, "M4_KACBlack", parent=h,
             origin=(0.0, CAN_REAR_Y, frame.BORE_Z))
    finish(c, mm(0.5), segments=1, angle=40)
    e = part("M4_KACCap", COLLECTION, _cap, ["M4_KACBlack", "M4_Bore"], parent=c,
             origin=(0.0, CAN_REAR_Y - CAN_LENGTH, frame.BORE_Z))
    finish(e, mm(0.5), segments=1, angle=40, cut=_vents)
    for ob in (h, c, e):
        ob.modifiers.remove(ob.modifiers["Bevel"])
    return h
