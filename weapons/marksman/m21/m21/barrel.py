"""The barrel, the gas cylinder under it, the front band, and the flash hider that carries the front
sight and the bayonet lug."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease, oval, turned

from . import frame, shading
from .frame import BORE_Z, BREECH_Y, P, Y, Z, made, mm, pts

BORE, CHAMBER = mm(3.9), mm(6.0)
# column, radius in mm
PROFILE = [(4345, 7.0), (4344, 7.1), (3700, 7.15), (3652, 7.3), (3640, 7.8), (3560, 7.8), (2700, 8.6), (2420, 11.0), (2300, 12.2), (2246, 12.2),
           (2244, 6.95)]
GAS_ROW = 259.0
# column, radius round the bore and round the gas cylinder, half width of the waist between them, in mm
FRONT_RING = [(3745, 7.4, 7.6, 3.2), (3752, 8.8, 8.1, 4.4), (3760, 9.5, 8.2, 5.6), (3822, 9.5, 8.2, 5.6)]
REAR_RING = [(3592, 9.0, 6.7, 5.6), (3640, 9.0, 6.7, 5.6), (3646, 8.4, 6.6, 4.4)]
LOCK = [(3822.6, 9.0, 8.2, 5.2), (3825, 9.4, 8.6, 5.7), (3846, 9.4, 8.6, 5.7), (3852, 8.7, 8.1, 5.2), (3855, 7.6, 7.2, 4.4)]
VALVE = (3632, 217)
SLOTS, SLOT_COLS, SLOT_HALF = 6, (4522.0, 4764.0), mm(1.95)

HIDER = [(4343, 7.7), (4346, 8.4), (4353, 9.0), (4438, 9.0), (4439, 7.7), (4481, 7.7), (4482, 9.0), (4497, 9.0), (4500, 8.6), (4796, 8.6), (4808, 8.2),
         (4820, 6.9), (4826, 5.6), (4828, 4.9)]
LUG = [(4383, 200, 0), (4383, 220.5, 0.4), (4388, 222, 0), (4388, 232, 0.5), (4397, 241, 0.8), (4388, 250, 0.5), (4388, 256, 0), (4455, 256, 0),
       (4455, 220.5, 0.3), (4478, 219.5, 1), (4486, 214, 1), (4486, 200, 0)]
FOOT = [(4383, 249, 0), (4383, 262, 0.7), (4456.5, 262, 0.7), (4456.5, 250.5, 0.7), (4398, 250.5, 0)]
SADDLE = [(4393, 140, 0), (4397, 122, 1.5), (4404, 114, 0.6), (4424, 111, 0), (4486, 110, 0.6), (4489, 124, 0.6), (4489, 140, 0)]
SEAT = [(4401.5, 82, 0.6), (4485.5, 80, 0.8), (4485, 113, 0), (4401.5, 114, 0)]
# up one ear: row, rear and front columns, inner and outer x in mm
EAR = [(84, 4428, 4483, 4.3, 7.0), (76, 4430, 4475, 4.5, 7.1), (64, 4433, 4476, 5.0, 7.7), (54, 4436, 4478, 5.7, 8.5), (46, 4441, 4476, 6.4, 9.2),
       (40.5, 4449, 4469, 7.0, 9.7), (38, 4455, 4463, 7.6, 9.6)]
BLADE = [(4440, 86, 0), (4440, 58, 0.5), (4446, 51, 0.5), (4466, 51, 0.4), (4466, 86, 0)]


def _barrel(bm):
    line = [(frame.BARREL_END, BORE), (frame.BARREL_END, mm(6.4)), (Y(4346), mm(6.4))] + [(Y(c), mm(r)) for c, r in PROFILE]
    line += [(BREECH_Y, mm(6.95)), (BREECH_Y, CHAMBER), (BREECH_Y - mm(50), CHAMBER), (BREECH_Y - mm(52), BORE)]
    turned(bm, line, BORE_Z, 32, closed=True)


def _eight(c, r0, r1, waist, count=14):
    """The outline round two tubes one above the other."""
    low = Z(GAS_ROW)
    out = []
    a = math.asin(max(-1.0, min(1.0, waist / r0)))
    for k in range(count + 1):  # from the waist on the left over the top
        t = -math.pi / 2 + a + (2 * math.pi - 2 * a) * k / count
        out.append((mm(r0) * math.cos(t), Y(c), BORE_Z + mm(r0) * math.sin(t)))
    b = math.asin(max(-1.0, min(1.0, waist / r1)))
    for k in range(count + 1):
        t = math.pi / 2 + b + (2 * math.pi - 2 * b) * k / count
        out.append((mm(r1) * math.cos(t), Y(c), low + mm(r1) * math.sin(t)))
    return out


def _gas(bm):
    """The cylinder, the collars that hold it to the barrel, and the seat of its valve."""
    low = Z(GAS_ROW)
    turned(bm, [(Y(3750), mm(7.75)), (Y(3606), mm(7.75))], low, 28)
    mesh.loft(bm, [_eight(c, *r) for c, *r in reversed(FRONT_RING)])
    mesh.loft(bm, [_eight(c, *r) for c, *r in reversed(REAR_RING)])
    y, z = P(*VALVE)
    mesh.lathe(bm, [(-mm(9.2), mm(3.6)), (-mm(8.8), mm(4.0)), (mm(8.6), mm(4.0)), (mm(9.0), mm(3.6))], (0, y, z), (1, 0, 0), 18)


def _lock(bm):
    mesh.loft(bm, [_eight(c, *r) for c, *r in reversed(LOCK)])


def _plug(bm):
    low = Z(260)
    turned(bm, [(Y(3951), mm(4.2)), (Y(3948), mm(4.7)), (Y(3926), mm(4.7))], low, 6)
    turned(bm, [(Y(3927), mm(4.8)), (Y(3922), mm(5.5)), (Y(3912), mm(5.7)), (Y(3869), mm(5.7)), (Y(3866), mm(5.4)), (Y(3860), mm(5.4)),
                (Y(3859), mm(6.4)), (Y(3850), mm(6.6))], low, 24)


def _valve(bm):
    y, z = P(*VALVE)
    mesh.lathe(bm, [(-mm(11.4), mm(2.5)), (-mm(11.1), mm(2.9)), (mm(9.9), mm(2.9)), (mm(10.2), mm(2.5))], (0, y, z), (1, 0, 0), 16)


def _valve_slot(bm):
    y, z = P(*VALVE)
    mesh.box(bm, (-mm(14), y - mm(0.6), z - mm(6)), (-mm(10.3), y + mm(0.6), z + mm(6)))


def _band(bm):
    """The stock's steel ferrule, and the front band that holds the handguard down on it."""
    def hood(c, half, top, foot, r):
        return mesh.rounded_rect(Y(c), mm(half), Z(foot), Z(top), mm(r * 0.35), mm(r), corner=6)
    mesh.loft(bm, [hood(3607, 17.0, 119, 193, 14), hood(3601, 18.6, 112, 193, 15.5), hood(3590, 19.6, 106, 193, 16.5), hood(3575, 19.9, 103, 193, 17),
                   hood(3564, 19.9, 102.5, 193, 17), hood(3562, 19.3, 105, 193, 16.4)])

    def cup(c, half, foot, top=184.0):
        ring = oval(Y(c), mm(half), Z(foot), Z(foot) + 2 * (Z(150) - Z(foot)), 2.5, 32)
        # the flat top narrows a little towards the middle, so that no two points of it meet
        return [(x * (1 - max(0.0, z - Z(top)) * 2.0), y, min(z, Z(top))) for x, y, z in ring]
    mesh.loft(bm, [cup(3602, 18.6, 311), cup(3598, 20.0, 316), cup(3567, 20.4, 317.5), cup(3563, 20.4, 317.5, 196), cup(3552, 20.8, 317, 196), cup(3550, 20.4, 315, 196)])
    # the lip under the stock's nose
    mesh.slab(bm, pts([(3549, 318, 1), (3558, 326, 1.5), (3578, 326, 2), (3596, 319, 2), (3604, 306, 1), (3560, 306, 0)]), -mm(9.5), mm(9.5), mm(1.4),
              steps=2)
    rings = [oval(Y(c), mm(h), Z(b), Z(t), 2.3, 32) for c, h, t, b in ((3613, 15.4, 122, 296), (3610, 17.0, 117, 304), (3599, 17.6, 114, 310))]
    mesh.loft(bm, rings)


def _hider(bm):
    line = [(Y(c), mm(r)) for c, r in reversed(HIDER)]
    line += [(Y(4343), mm(7.25)), (Y(4516), mm(7.25)), (Y(4517), mm(5.7)), (Y(4798), mm(5.7)), (Y(4804), mm(4.3)), (Y(4827), mm(4.3))]
    turned(bm, line, BORE_Z, 36, closed=True)


def _hider_cuts(bm):
    c0, c1 = SLOT_COLS
    for k in range(SLOTS):
        a = math.radians(30 + 60 * k)
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        flat = mesh.fillet([(Y(c1), -SLOT_HALF, mm(1.9)), (Y(c1), SLOT_HALF, mm(1.9)), (Y(c0), SLOT_HALF, mm(1.9)), (Y(c0), -SLOT_HALF, mm(1.9))], 0.0, 3)
        mesh.loft(bm, [[(u[0] * r + v[0] * w, y, BORE_Z + u[1] * r + v[1] * w) for y, w in flat] for r in (mm(4.2), mm(12))])


def _nut(bm):
    turned(bm, [(Y(4479), mm(8.1)), (Y(4477), mm(8.75)), (Y(4443), mm(8.75)), (Y(4441), mm(8.1))], BORE_Z, 32)


def _nut_cuts(bm):
    for k in range(4):
        a = math.radians(45 * k)
        s = [(mm(20) * math.cos(a) * e - mm(1.3) * math.sin(a) * f, BORE_Z + mm(20) * math.sin(a) * e + mm(1.3) * math.cos(a) * f)
             for e, f in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
        mesh.extrude_y(bm, s, Y(4490), Y(4469))


def _sight(bm):
    mesh.slab(bm, pts(SADDLE), -mm(7.4), mm(7.4), mm(0.8), steps=1)
    mesh.slab(bm, pts(SEAT), -mm(7.0), mm(7.0), mm(0.5), steps=1)
    for side in (1, -1):
        rings = []
        for r, c0, c1, x0, x1 in EAR:
            y0, y1, e = Y(c0), Y(c1), mm(0.7)
            rings.append([(side * mm(x), y, Z(r)) for x, y in ((x0, y0), (x1 - 0.7, y0), (x1, y0 - e), (x1, y1 + e), (x1 - 0.7, y1), (x0, y1))])
        mesh.loft(bm, rings)
    mesh.slab(bm, pts(BLADE), -mm(0.85), mm(0.85), 0.0)
    y, z = P(4401.5, 98)
    mesh.lathe(bm, [(-mm(1), mm(3.0)), (mm(0.5), mm(3.0)), (mm(0.8), mm(2.6)), (mm(0.8), mm(1.5)), (-mm(0.6), mm(1.4))], (0, y, z), (0, 1, 0), 14)
    mesh.slab(bm, pts(LUG), -mm(4.4), mm(4.4), mm(0.5), steps=1)
    mesh.slab(bm, pts(FOOT), -mm(6.6), mm(6.6), mm(0.5), steps=1)


def _sight_cuts(bm):
    turned(bm, [(Y(4500), mm(8.7)), (Y(4370), mm(8.7))], BORE_Z, 32)


def build():
    dark, steel = shading.PHOSPHATE, shading.STEEL
    crease(made("Barrel", _barrel, dark, 0.2, angle=179, segments=1))
    crease(made("FrontBand", _band, steel, 0.2, angle=179, segments=1), 40)
    crease(made("GasCylinder", _gas, dark, 0.2, angle=179, segments=1), 38)
    crease(made("GasLock", _lock, dark, 0.2, angle=179, segments=1), 38)
    crease(made("GasPlug", _plug, shading.KNURLED, 0.2, (0.0, *P(3890, 260)), 179, segments=1), 34)
    made("GasValve", _valve, shading.BOLT, 0.2, angle=179, sharp=34, segments=1, cut=_valve_slot)
    made("FlashHider", _hider, dark, 0.2, angle=179, sharp=34, segments=1, cut=_hider_cuts)
    made("HiderNut", _nut, shading.KNURLED, 0.2, (0.0, Y(4460), BORE_Z), 179, sharp=34, segments=1, cut=_nut_cuts)
    made("FrontSight", _sight, dark, 0.2, angle=179, sharp=38, segments=1, cut=_sight_cuts)
