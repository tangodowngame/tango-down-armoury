"""The barrel, threaded for a suppressor, with the rubber ring behind the thread, and its recoil rod."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fuse

from . import frame, shading
from .frame import Y, Z, made, mm

BORE_R, CHAMBER_R, CHAMBER = mm(5.75), mm(6.05), mm(22.8)
# the outside, from the muzzle back: (column, radius in mm)
NOSE = ((7.3, 6.1), (9.6, 6.9), (16.6, 6.9), (17.2, 6.4), (19.2, 6.4), (19.8, 7.35))
# start and end column, pitch in mm, outer radius, and the grooves' two depths, which differ so that no two close flanks lie parallel
THREAD = (19.8, 33.6, 1.0, 7.35, (6.75, 6.6))
SHOULDER = ((34.4, 6.7), (36.8, 6.7), (37.4, 7.5), (74, 7.5), (78, 6.7), (360, 6.7))
RING = ((58.0, 6.95), (59.2, 7.85), (61.2, 8.02), (63.2, 7.85), (64.4, 6.95))
# the hood that fills the port, its end tucked under the slide: (column, top row)
HOOD = ((332, 38.0), (334, 36.0), (412.5, 36.0), (413.2, 46.5), (424.0, 46.5))
LUG = (356, 106.0, mm(6.4))
# the rod stops short of the lug, and is thinner behind the slide's nose to clear the tilted barrel
ROD, ROD_STEP = (47.5, 326), 68


def _tube(bm):
    line = [(Y(c), mm(r)) for c, r in NOSE]
    c0, c1, pitch, out, root = THREAD
    y, end, k = Y(c0), Y(c1), 0
    while y + mm(pitch) < end:
        line += [(y + mm(pitch * 0.5), mm(root[k % 2])), (y + mm(pitch), mm(out))]
        y, k = y + mm(pitch), k + 1
    line += [(Y(c), mm(r)) for c, r in SHOULDER]
    mesh.lathe(bm, [(at - frame.MUZZLE_Y, r) for at, r in line], (0, frame.MUZZLE_Y, frame.BORE_Z), (0, 1, 0), 24)


def _hood(bm):
    rings = []
    for col, top in HOOD:
        y = frame.BREECH_Y if col == HOOD[-1][0] else Y(col)
        right = [(6.4, top), (9.6, max(47.0, top + 5)), (9.6, 84), (6.0, 93)]
        rings.append([(mm(s * x), y, Z(r)) for s, side in ((1, right), (-1, right[::-1])) for x, r in side])
    mesh.loft(bm, rings)


def _lug(bm):
    col, row, half = LUG
    mesh.box(bm, (-half, Y(col), Z(row)), (half, frame.BREECH_Y - mm(2), Z(84)))


def _bore(bm):
    length = frame.BREECH_Y - frame.MUZZLE_Y
    mesh.lathe(bm, [(-mm(2), mm(6.6)), (0.0, mm(6.6)), (mm(0.6), CHAMBER_R), (CHAMBER, CHAMBER_R),
                    (CHAMBER + mm(0.4), BORE_R), (length - mm(0.8), BORE_R), (length, mm(6.0)), (length + mm(2), mm(6.0))],
               (0, frame.BREECH_Y, frame.BORE_Z), (0, -1, 0), 24)


def _ramp(bm):
    y, z = frame.BREECH_Y, frame.BORE_Z
    mesh.cylinder(bm, (0, y + mm(8), z - mm(13)), (0, y - mm(5), z - mm(3.2)), mm(5.4), 14)


def _ring(bm):
    mesh.lathe(bm, [(Y(c) - Y(RING[0][0]), mm(r)) for c, r in RING], (0, Y(RING[0][0]), frame.BORE_Z), (0, 1, 0), 24,
               closed=True)


def _rod(bm):
    y0, y1 = (Y(c) for c in ROD)
    mesh.lathe(bm, [(mm(1.0), 0.0), (mm(1.0), mm(1.6)), (0.0, mm(1.9)), (0.0, mm(2.8)), (mm(0.5), mm(3.3)),
                    (Y(ROD_STEP) - y0, mm(3.3)), (Y(ROD_STEP) - y0 + mm(0.5), mm(2.6)), (y1 - y0, mm(2.6)), (y1 - y0, 0.0)], (0, y0, frame.ROD_Z), (0, 1, 0), 16)


def build():
    at = (0.0, frame.MUZZLE_Y, frame.BORE_Z)
    barrel = made("Barrel", fuse(_tube, _hood, _lug), shading.BARREL, 0.3, at, TURNED, sharp=30, segments=1, first=(_ramp,),
                  cut=_bore)
    made("BarrelRing", _ring, shading.RUBBER, 0.1, at, TURNED, segments=1, parent=barrel)
    made("RecoilRod", _rod, shading.STEEL, 0.2, (0.0, Y(ROD[0]), frame.ROD_Z), TURNED, segments=1)
