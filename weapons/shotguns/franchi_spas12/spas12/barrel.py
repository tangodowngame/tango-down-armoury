import math

from weapon_kit import mesh
from weapon_kit.shotgun import BORE_R, TURNED, barrel, points

from . import frame, shading
from .frame import FRAME, P, Y, Z, made, mm

R = frame.BARREL_R
RING_REAR, RING_FRONT = Y(1131), frame.MUZZLE_Y + mm(0.7)
RING = [(1131, 11.0), (1133, 12.2), (1140, 12.3), (1140.6, 11.6), (1142, 11.6), (1142.6, 12.3),
        (1150, 12.3), (1150.5, 11.8), (1151.5, 11.8), (1152, 12.4), (1169.5, 12.4), (1170, 11.8),
        (1171, 11.8), (1171.5, 12.2), (1178, 12.1), (1181, 11.6), (1181.7, 10.8)]
TUBE_NOSE = ((mm(3.2), frame.TUBE_R), (mm(1.4), frame.TUBE_R - mm(0.7)),
             (mm(0.3), frame.TUBE_R - mm(2.0)), (0.0, frame.TUBE_R - mm(3.0)), (0.0, 0.0))
NUT = [(990.5, 13.7), (991.5, 14.2), (1008, 14.2), (1009, 13.7), (1010, 13.7), (1010.4, 14.8),
       (1013.4, 14.8)]
THREAD = [(1016.4, 15.2), (1019, 15.2), (1020, 14.3), (1023.5, 14.3), (1026.5, 13.7)]
PLATE_COLS = (1013.2, 1016.6)
PLATE_R = mm(16.0)
EAR_ROW = 114.5
SPRING = (606.0, 742.0)
SLEEVE = [(742, 15.0), (762, 15.0)]

FRONT_BASE = [(1083, 47, 0), (1083, 44.2, 0.6), (1086, 41.2, 1), (1106, 39.8, 1),
              (1126.6, 39.8, 0.5), (1128.6, 47, 0)]
FRONT_POST = [(1105, 42, 0), (1105, 39.6, 1), (1108.4, 35, 1.5), (1108.4, 20.5, 0.4),
              (1122.6, 20.5, 0.4), (1127, 42, 0)]


def _barrel(bm):
    length = frame.BREECH_Y - frame.MUZZLE_Y
    barrel.turned(bm, frame.BREECH_Y, frame.BORE_Z, BORE_R,
                  [(0.0, mm(12.2)), (mm(0.6), mm(12.8)), (mm(12), mm(12.8)), (mm(16), R),
                   (length - mm(0.6), R), (length, R - mm(0.6))])


def _turned(bm, z, stations, bore):
    y = Y(stations[0][0])
    barrel.turned(bm, y, z, bore, [(y - Y(c), mm(r)) for c, r in stations], 28)


def _tube(bm):
    barrel.magazine_tube(bm, frame.TUBE_REAR_Y, frame.TUBE_FRONT_Y, frame.TUBE_Z, frame.TUBE_R,
                         frame.TUBE_WALL, TUBE_NOSE)


def _tube_nut(bm):
    for stations in (NUT, THREAD, SLEEVE):
        _turned(bm, frame.TUBE_Z, stations, frame.TUBE_R - mm(0.3))


def _sling_plate(bm):
    """The steel washer behind the tube's thread ring, with an ear below."""
    foot = Z(EAR_ROW)
    n = 24
    outline = [(-mm(4), foot + mm(2)), (-mm(2), foot), (mm(2), foot), (mm(4), foot + mm(2))]
    for k in range(n + 1):
        a = math.radians(-65 + 310 * k / n)
        outline.append((PLATE_R * math.cos(a), frame.TUBE_Z + PLATE_R * math.sin(a)))
    mesh.extrude_y(bm, outline, Y(PLATE_COLS[1]), Y(PLATE_COLS[0]))


def _front_sight(bm):
    mesh.slab(bm, points(FRAME, FRONT_BASE), -mm(4.5), mm(4.5), mm(1.0), steps=1)
    mesh.slab(bm, points(FRAME, FRONT_POST), -mm(1.7), mm(1.7), mm(0.3), steps=1)


def build():
    steel = shading.STEEL
    made("Barrel", _barrel, steel, 0.3, angle=TURNED)
    made("MuzzleRing", lambda bm: _turned(bm, frame.BORE_Z, RING, R - mm(0.1)), steel, 0.3,
         (0.0, RING_REAR, frame.BORE_Z), TURNED)
    made("MagTube", _tube, steel, 0.3, angle=TURNED)
    made("TubeNut", _tube_nut, steel, 0.3, angle=TURNED)
    made("SlingPlate", _sling_plate, steel, 0.3, segments=1)
    made("RecoilSpring", lambda bm: barrel.recoil_spring(bm, Y(SPRING[1]), Y(SPRING[0]),
                                                         frame.TUBE_Z, frame.TUBE_R + mm(0.15)),
         shading.BRIGHT, 0.2, angle=TURNED)
    made("FrontSight", _front_sight, steel, 0.25, segments=1)
