import math

from weapon_kit import mesh
from weapon_kit.shotgun import BORE_R, TURNED, barrel, points

from . import frame, shading
from .frame import FRAME, P, Y, Z, made, mm

# (col, radius in mm) forward of the breech
BARREL = [(1467.8, 12.6), (1468.6, 13.8), (1480, 13.8), (1500, 13.3), (1550, 12.6),
          (1600, 12.0), (1700, 11.1), (1800, 10.4), (1950, 10.1), (2300, 10.1),
          (2500, 10.8), (2640, 11.3)]
MUZZLE_R = mm(11.3)
NUT = [(1989.3, 18.8), (1991.5, 19.4), (2014, 19.4), (2020, 18.2), (2023, 16.2), (2046, 16.0),
       (2047.5, 15.4)]
GAS_BLOCK = [(1995, 118, 0), (2070, 118, 0), (2070, 126, 1), (2068, 137, 2), (2046, 141, 2),
             (2020, 150, 0), (1995, 150, 0)]
SLING = (2051.5, 2062.0)
SLING_TOP, SLING_R = 113.0, mm(14.8)
LOOP = (2043.0, 2055.0, 212.0, 246.0)
RING = [(2567, 15.2), (2569, 16.0), (2616, 16.0), (2618, 15.4)]
SADDLE = [(2531, 113, 0), (2638, 113, 0), (2638, 121, 0), (2531, 121, 0)]
NECK = [(2570, 119.5, 0), (2612, 119.5, 0), (2614, 150, 0), (2572, 150, 0)]
STOP = [(2526, 116, 0), (2580, 116, 0), (2580, 140, 0), (2526, 134.5, 1)]
CAP = [(0, 15.2), (0.8, 16.4), (13.2, 16.4), (18.4, 14.0), (22.4, 9.6), (24.6, 4.0), (25.4, 3.0)]
CAP_REAR = 2621.6
CLICKS = 24
FLUTES = 10


def _barrel(bm):
    length = frame.BREECH_Y - frame.MUZZLE_Y
    outer = [(0.0, mm(12.0)), (mm(0.6), mm(12.6))]
    outer += [(frame.BREECH_Y - Y(c), mm(r)) for c, r in BARREL]
    barrel.turned(bm, frame.BREECH_Y, frame.BORE_Z, BORE_R,
                  outer + [(length - mm(0.8), MUZZLE_R), (length, MUZZLE_R - mm(0.8))])


def _tube(bm):
    r = frame.TUBE_R
    barrel.magazine_tube(bm, frame.TUBE_REAR_Y, frame.TUBE_FRONT_Y, frame.TUBE_Z, r,
                         frame.TUBE_WALL, ((mm(0.5), r), (0.0, r - mm(0.5)), (0.0, 0.0)))


def _collar(bm, stations):
    y = Y(stations[0][0])
    barrel.turned(bm, y, frame.TUBE_Z, frame.TUBE_R - mm(0.3),
                  [(y - Y(c), mm(r)) for c, r in stations])


def _gas_block(bm):
    """The block under the barrel that holds the two gas pistons, and the collar below it."""
    _collar(bm, NUT)
    mesh.slab(bm, points(FRAME, GAS_BLOCK), -mm(8.5), mm(8.5), mm(1.5), steps=1)


def _sling_plate(bm):
    """The plate in front of the gas block, up past the barrel's flanks, with the loop below."""
    cz, r, top = frame.TUBE_Z, SLING_R, P(SLING[0], SLING_TOP)[1]
    half = mm(11.5)
    turn = math.acos(half / r)
    n = 24
    arc = [math.pi / 2 + (math.pi / 2 - turn) + (2 * math.pi - 2 * (math.pi / 2 - turn)) * k / n
           for k in range(n + 1)]
    outline = [(half, top - mm(1.5)), (half - mm(1.5), top), (-half + mm(1.5), top),
               (-half, top - mm(1.5))]
    outline += [(r * math.cos(a), cz + r * math.sin(a)) for a in arc]
    mesh.extrude_y(bm, outline, Y(SLING[1]), Y(SLING[0]))
    c0, c1, r0, r1 = LOOP
    z0, z1 = P(c0, r1)[1], P(c0, r0)[1]
    foot = mm(3.0)
    mesh.extrude_y(bm, [(-mm(8), z1), (-mm(8), z0 + foot), (-mm(8) + foot, z0), (mm(8) - foot, z0),
                        (mm(8), z0 + foot), (mm(8), z1)], Y(c1), Y(c0))


def _sling_cuts(bm):
    c0, c1, r0, r1 = LOOP
    z = P(c0, r1)[1] + mm(2.4)
    mesh.box(bm, (-mm(5.4), Y(c1 + 4), z), (mm(5.4), Y(c0 - 4), z + mm(4.6)))


def _front_ring(bm):
    """The ring that hangs the tube's front from the barrel."""
    _collar(bm, RING)
    mesh.slab(bm, points(FRAME, SADDLE), -mm(10.4), mm(10.4), mm(0.4), steps=1)
    mesh.slab(bm, points(FRAME, NECK), -mm(9.0), mm(9.0), mm(1.2), steps=1)
    mesh.slab(bm, points(FRAME, STOP), -mm(5.0), mm(5.0), mm(0.6), steps=1)


def _cap(bm):
    """The magazine cap: a ring of clicks behind, flutes for the fingers, a blunt nose."""
    y, z = Y(CAP_REAR), frame.TUBE_Z
    mesh.lathe(bm, [(0.0, 0.0)] + [(mm(d), mm(r)) for d, r in CAP] + [(mm(CAP[-1][0]), 0.0)],
               (0.0, y, z), (0, -1, 0), 40)
    rings = []
    for d, tooth in ((-mm(1.4), 0.0), (-mm(1.3), mm(0.7)), (mm(0.4), mm(0.7))):
        rings.append([((mm(14.6) + tooth * (k % 2)) * math.cos(math.pi * k / CLICKS),
                       y - d, z + (mm(14.6) + tooth * (k % 2)) * math.sin(math.pi * k / CLICKS))
                      for k in range(2 * CLICKS)])
    mesh.loft(bm, rings)


def _cap_cuts(bm):
    y, z = Y(CAP_REAR), frame.TUBE_Z
    for k in range(FLUTES):
        with mesh.transformed(bm, mesh.about((0, y, z), (0, 1, 0), 360 * k / FLUTES)):
            mesh.box(bm, (-mm(1.7), y - mm(30), z + mm(15.3)), (mm(1.7), y - mm(3.4), z + mm(20)))


def build():
    steel = shading.STEEL
    made("Barrel", _barrel, steel, 0.3, angle=TURNED)
    made("MagTube", _tube, steel, 0.3, angle=TURNED)
    made("GasBlock", _gas_block, steel, 0.3, angle=60, segments=1)
    made("SlingPlate", _sling_plate, steel, 0.3, merge=mm(0.12), sharp=35, segments=1,
         cut=_sling_cuts)
    made("FrontRing", _front_ring, steel, 0.3, angle=60, segments=1)
    made("TubeCap", _cap, steel, 0.3, (0.0, Y(CAP_REAR), frame.TUBE_Z), merge=mm(0.1), sharp=35,
         segments=1, cut=_cap_cuts)
