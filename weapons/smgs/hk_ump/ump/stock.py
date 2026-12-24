"""The skeleton stock. It is one object with its origin on the hinge pin: turning it 180 degrees
about Z folds it along the receiver's right side."""
import math

from weapon_kit import mesh
from weapon_kit.hk_rifle import points
from weapon_kit.hk_rifle.furniture import _ring as ring

from . import frame, receiver, shading
from .frame import FRAME, P, Y, Z, made, mm

FOLD_DEGREES = 180.0
# (col, top row, bottom row, half width at the belly, at the crown, the crown's radius)
BEAM = [(557.2, 78.6, 213.0, 20.4, 16.0, 6.5), (538.0, 79.6, 213.0, 20.4, 15.2, 7.5),
        (529.0, 81.6, 213.0, 20.2, 14.6, 8.0), (520.0, 84.9, 213.0, 19.8, 13.8, 8.5),
        (510.0, 89.8, 213.0, 19.0, 12.8, 9.0), (500.0, 95.4, 212.5, 18.0, 11.8, 9.0),
        (493.0, 99.5, 205.0, 17.2, 11.3, 9.0), (487.0, 102.9, 187.0, 16.5, 11.0, 9.0),
        (479.0, 107.3, 169.0, 15.7, 10.5, 9.0), (470.0, 111.7, 161.5, 15.2, 10.2, 9.0),
        (460.0, 115.7, 158.0, 14.8, 10.0, 9.0), (450.0, 119.1, 157.5, 14.4, 9.8, 9.0),
        (438.0, 122.2, 157.5, 14.1, 9.6, 9.0), (420.0, 124.8, 157.5, 14.0, 9.4, 9.0),
        (398.0, 126.2, 157.5, 14.0, 9.4, 9.0), (250.0, 126.0, 157.5, 14.0, 9.4, 9.0),
        (54.0, 124.2, 157.5, 14.6, 10.0, 9.0)]
STEPS = (3, 3, 4)
TOE = [(500, 213, 0), (470, 213.3, 20), (452, 217, 12), (100, 346.5, 10), (86, 351, 4), (54, 351, 0),
       (54, 331, 0), (82, 331, 14), (330, 236, 0), (470, 190, 0), (500, 190, 0)]
WEB = [(60, 150, 0), (505, 150, 0), (505, 212, 0), (450, 212, 0), (93, 340.6, 0), (60, 340.6, 0)]
WEB_HALF = mm(6.2)
POST = [(53, 150, 0), (71.5, 150, 0), (71.5, 345, 0), (53, 345, 0)]
HOLES = ([(72.5, 159.5, 0), (274, 159.5, 11), (271, 178, 10), (254, 262, 18), (136, 309, 6),
          (112, 314.5, 7), (106, 300, 6), (91, 296, 8), (72.5, 291, 12)],
         [(295, 160.5, 13), (389, 160.5, 13), (389.5, 215, 17), (322, 242.5, 14), (294.5, 224, 14)])
EYES = ((91, 315, 3.4), (406, 184, 3.4))
PAD = [(52.6, 124, 2), (30, 123.6, 7), (15.6, 131, 5), (16.4, 145, 30), (20.4, 185, 60),
       (20.8, 270, 60), (17.4, 325, 30), (16, 341, 6), (32, 351.4, 7), (52.6, 351.4, 2)]


def _beam(bm):
    rings = []
    for col, top, bottom, belly, crown, r in BEAM:
        low = Z(bottom)
        mid = Z(top + (bottom - top) * (0.45 if bottom < 200 else 0.55))
        side = [(mm(belly - 2.6), low, mm(3.0)), (mm(belly), mid, mm(8.0)),
                (mm(crown), Z(top), mm(r))]
        rings.append(ring(Y(col), side, STEPS))
    mesh.loft(bm, rings)


def _stock(bm):
    _beam(bm)
    mesh.slab(bm, points(FRAME, TOE), -mm(13.2), mm(13.2), mm(4.4), steps=3)
    mesh.slab(bm, points(FRAME, WEB), -WEB_HALF, WEB_HALF, 0.0)
    mesh.slab(bm, points(FRAME, POST), -mm(12.0), mm(12.0), mm(3.0), steps=2)
    for col, row, r in EYES:
        for s in (1, -1):
            mesh.cylinder(bm, (s * mm(4), *P(col, row)), (s * mm(7.4), *P(col, row)), mm(r + 2.6), 18)
    x, y = frame.HINGE
    top, bottom = receiver.HINGE_BAY
    mesh.cylinder(bm, (x, y, Z(bottom - 0.8)), (x, y, Z(top + 0.8)), frame.HINGE_R, 16)
    arm = [(y, Z(bottom - 0.8), 0), (Y(522), Z(bottom - 0.8), mm(1)), (Y(522), Z(top + 0.8), mm(1)),
           (y, Z(top + 0.8), 0)]
    mesh.slab(bm, arm, x - frame.HINGE_R + mm(0.2), -mm(17.4), mm(1.0), steps=1)


def _catch_disc(bm):
    """The release on the left of the nose, ribbed across."""
    x, (y, z) = mm(18.4), P(521, 163)
    mesh.lathe(bm, [(0, 0), (0, mm(13.0)), (mm(2.6), mm(13.0)), (mm(3.2), mm(12.4)), (mm(3.2), 0)],
               (x, y, z), (1, 0, 0), 28)
    for k in range(5):
        a = mm(-1.0 + 2.1 * k)
        h = math.sqrt(max(0.0, mm(11.4) ** 2 - a * a))
        lean = 0.24
        rib = mesh.strip([(y + a - h * lean * 0.8, z + h * 0.86), (y + a + h * lean * 0.8, z - h * 0.86)],
                         mm(1.0))
        mesh.prism(bm, rib, x + mm(2.0), x + mm(4.4))


def _box(bm, c0, c1, r0, r1, x0, x1):
    (y0, z0), (y1, z1) = P(c0, r1), P(c1, r0)
    mesh.box(bm, (x0, min(y0, y1), z0), (x1, max(y0, y1), z1))


def _cuts(bm):
    for hole in HOLES:
        mesh.prism(bm, mesh.fillet(points(FRAME, hole), 0.0, segs=4), -mm(30), mm(30))
    for col, row, r in EYES:
        y, z = P(col, row)
        mesh.cylinder(bm, (-mm(30), y, z), (mm(30), y, z), mm(r), 18)
    r0, r1 = receiver.LUG
    x0, x1 = receiver.LUG_X
    # the nose's hollow, wide enough to the left for the lug to swing out of
    _box(bm, 514.5, 575, r0 - 4, r1 + 4, x0 - mm(2.0), x1 + mm(4.6))
    # clear of the receiver's knuckles both open and folded
    for top, bottom in receiver.KNUCKLES:
        _box(bm, 515, 575, top - 8, bottom + (1.2 if bottom < 150 else 8), -mm(40), -mm(15.3))
    _box(bm, 547, 553, 150, 178, mm(10), mm(40))


def _pad(bm):
    """The butt pad, hollowed to the shoulder and rounded across."""
    mesh.slab(bm, points(FRAME, PAD), -mm(16.2), mm(16.2), mm(5.0), steps=3)


def build():
    hinge = (*frame.HINGE, frame.BORE_Z)
    ob = made("Stock", _stock, shading.POLYMER, 0.5, hinge, merge=mm(0.2), segments=1, cut=_cuts)
    pad = made("ButtPad", _pad, shading.RUBBER, 0.3, segments=1)
    disc = made("StockRelease", _catch_disc, shading.POLYMER, 0.25, segments=1)
    for child in (pad, disc):
        child.parent = ob
        child.location = tuple(-c for c in hinge)
