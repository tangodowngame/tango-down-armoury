import math

from weapon_kit import mesh
from weapon_kit.maker import TURNED

from . import frame, shading
from .frame import Y, made, mm

BORE_R = mm(2.85)
BARREL_R, RIB_R, PLAIN_R = mm(6.0), mm(7.05), mm(6.6)
RIB_COLS = [1667 + 16.2 * k for k in range(9)]
HIDER_R, HIDER_BORE = mm(10.4), mm(6.9)
HIDER_REAR = 1825
HIDER_LENGTH = Y(HIDER_REAR) - frame.MUZZLE_Y
SLOT_COLS, SLOTS = (1878, 1940), 6


def _lathe(bm, stations, segs=24):
    """stations: (picture column, radius), muzzle first."""
    mesh.lathe(bm, [(Y(c) - frame.MUZZLE_Y, r) for c, r in stations],
               (0, frame.MUZZLE_Y, frame.BORE_Z), (0, 1, 0), segs, closed=True)


def _barrel(bm):
    crown = 1886
    breech = crown - frame.BARREL / frame.px(1)
    line = [(crown, BORE_R + mm(0.6)), (crown, BARREL_R - mm(0.6)), (crown - 2, BARREL_R),
            (1838, BARREL_R), (1838, PLAIN_R), (RIB_COLS[-1] + 5, PLAIN_R)]
    for c in reversed(RIB_COLS):
        line += [(c + 3.2, BARREL_R), (c + 2.2, RIB_R), (c - 2.6, RIB_R), (c - 3.6, BARREL_R)]
    line += [(1600, BARREL_R + mm(1.0)), (1599, mm(9.6)), (1540, mm(9.6)), (1539, mm(8.0)),
             (breech, mm(8.0)), (breech, BORE_R), (crown - 1.5, BORE_R)]
    _lathe(bm, line)


def _ring(bm):
    """The collar that seats a rifle grenade, which slides on the barrel."""
    r_in = mm(7.4)
    line = [(1652, r_in), (1652, mm(8.6)), (1649, mm(10.2)), (1640, mm(10.6)), (1639, mm(9.6)),
            (1636, mm(9.6)), (1635, mm(10.7)), (1627, mm(10.7)), (1626, mm(10.0)),
            (1623.5, mm(10.0)), (1622, mm(13.0)), (1617, mm(14.6)), (1604, mm(14.7)),
            (1602, mm(14.0)), (1602, r_in)]
    _lathe(bm, line, 28)


def _hider(bm):
    r = HIDER_R
    line = [(1952, mm(6.2)), (1952, r - mm(1.4)), (1951, r - mm(0.6)), (1948, r), (1867, r),
            (1866, r - mm(0.5)), (1862, r - mm(0.5)), (1861, r), (1856, r), (1855, r - mm(0.5)),
            (1846, r - mm(0.5)), (1845, r), (1840, r), (1839, r - mm(0.8)), (1835, r - mm(0.8)),
            (1834, r), (1829, r), (HIDER_REAR, r - mm(1.2)), (HIDER_REAR, HIDER_BORE),
            (1946, HIDER_BORE)]
    _lathe(bm, line, 30)


def _hider_cuts(bm):
    a, b = (Y(c) for c in SLOT_COLS)
    m, w = (a + b) / 2, mm(2.4)
    eye = [(a, 0), (a + (m - a) * 0.45, w * 0.72), (m, w), (b + (m - b) * 0.45, w * 0.72), (b, 0),
           (b + (m - b) * 0.45, -w * 0.72), (m, -w), (a + (m - a) * 0.45, -w * 0.72)]
    z = frame.BORE_Z
    for k in range(SLOTS):
        with mesh.transformed(bm, mesh.about((0, 0, z), (0, 1, 0), 360 * k / SLOTS + 10)):
            mesh.prism(bm, [(y, z + h) for y, h in eye], mm(4), mm(14))
    for k in range(4):
        t = math.radians(45 + 90 * k + 22)
        d = (math.cos(t), 0, math.sin(t))
        y = Y(1851)
        mesh.cylinder(bm, (d[0] * mm(5), y, z + d[2] * mm(5)), (d[0] * mm(13), y, z + d[2] * mm(13)),
                      mm(1.7), 8)


def build():
    made("Barrel", _barrel, shading.PARKERISED, 0.3, angle=TURNED, sharp=30, segments=1, cut=_none)
    made("GrenadeRing", _ring, shading.PARKERISED, 0.3, (0.0, Y(1612), frame.BORE_Z), segments=1,
         angle=TURNED, sharp=30, cut=_none)
    made("FlashHider", _hider, shading.PARKERISED, 0.3, (0.0, frame.MUZZLE_Y, frame.BORE_Z),
         TURNED, sharp=40, segments=1, cut=_hider_cuts)


def _none(bm):
    """No cut: a far-off cutter only so that the turned part keeps marked creases."""
    mesh.box(bm, (1, 1, 1), (1.01, 1.01, 1.01))
