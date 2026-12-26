"""The barrel group: the heavy barrel with its muzzle nut, the gas block and tube, the cleaning rod,
the band that steadies it, and the front sight."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.ak import barrel as ak
from weapon_kit.ak import placed as ak_placed
from weapon_kit.ak import sights
from weapon_kit.maker import TURNED
from weapon_kit.shapes import across, crease, turned

from . import frame, shading
from .frame import BORE_Z, GAS_Z, P, Y, line, made, mm, pts

NUT = mm(13.2)
BARREL = [(4.6, 5.2), (22.5, 5.2), (22.7, 7.0), (30, 7.5), (296.5, 7.5), (299, 8.6), (446, 8.6), (448, 9.0)]
BLOCK = 452.0
COLLAR = (mm(33.7), mm(11.4))
CHAMBER = (Y(541), mm(34), mm(9.0))
WEB = [(538, 46, 0), (503, 39, 0.5), (495.5, 51, 9), (485, 62, 9), (470, 69.6, 12), (455, 71, 1), (455, 88, 0),
       (504.4, 88, 0), (504.4, 71, 3), (513, 62.4, 4), (538, 61, 0)]
SLOPE = [(505.5, 26), (493.5, 48), (483, 63), (436, 63), (436, 26)]
LUG = [(485, 103, 0), (486, 112, 2), (491, 121, 1), (494, 124, 1.4), (502, 124, 1.4), (504, 117.5, 1), (504.4, 103, 0)]
TUBE = [(540, 7.6), (540, 8.6), (600, 8.6), (602, 9.6), (628, 9.6), (630, 9.0), (813.5, 9.0), (815, 11.2), (828, 11.2)]
FLUTES = (546, 597)
BAND = [(298, 9.8), (302.4, 9.8), (303.4, 10.8), (316.4, 10.8), (317.4, 9.8), (320, 9.8)]
BAND_LUG = [(303, 100, 0), (303, 118, 1.6), (317, 118, 1.6), (317, 100, 0)]
ROD = ((30.0, 109.8), (638.0, 120.4))


def _barrel(bm):
    end = [(frame.MUZZLE_Y + frame.BARREL, mm(9.0))]
    ak.barrel(bm, BORE_Z, line(BARREL) + end)


def _gas_block(bm):
    web = [(y - Y(BLOCK), z - BORE_Z, r) for y, z, r in pts(WEB)]
    ak.gas_block(bm, Y(BLOCK), BORE_Z, GAS_Z, COLLAR, CHAMBER, web=web)
    ak.pins(bm, [P(462, 104.5), P(478, 104.5)], mm(1.5), mm(7.4))
    mesh.slab(bm, pts(LUG), -mm(3.8), mm(3.8), mm(0.8), steps=1)


def _gas_block_cuts(bm):
    mesh.prism(bm, [P(*p) for p in SLOPE], -mm(20), mm(20))
    # the two gas ports each side, behind the chamber
    for row in (41.5, 51.5):
        y, z = P(536, row)
        for s in (1, -1):
            across(bm, (y, z), mm(1.1), s * mm(6.4), s * mm(14), 8)


def _gas_tube(bm):
    turned(bm, line(TUBE), GAS_Z, 28)


def _gas_tube_cuts(bm):
    y0, y1 = (Y(c) for c in FLUTES)
    ak.flutes(bm, GAS_Z, mm(8.6), y0, y1, angles=(90.0, -90.0, 32.0, -32.0, 148.0, -148.0))


def _band(bm):
    inner = mm(6.0)
    turned(bm, [(Y(BAND[0][0]), inner), *line(BAND), (Y(BAND[-1][0]), inner)], BORE_Z, 28, closed=True)
    mesh.slab(bm, pts(BAND_LUG), -mm(3.6), mm(3.6), mm(1.0), steps=2)


def _rod(bm):
    a, b = (Vector((0.0, *P(*p))) for p in ROD)
    n = (b - a).length
    r = mm(2.1)
    mesh.lathe(bm, [(0, mm(1.6)), (mm(0.8), mm(2.6)), (mm(7), mm(2.6)), (mm(8), r), (n, r)], a, b - a, 12)


def _ears(bm, y, segs=28):
    """The ring round the post, its front and rear edges drawing in towards the top so that the ears
    are round from the side."""
    r, r_in = mm(9.6), mm(7.5)
    zc = sights.hood_z(BORE_Z, r)
    rings = []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        t = min(1.0, max(0.0, (math.cos(a) - 0.35) / 0.60))
        draw = 1 - math.sqrt(1 - t * t)
        y0, y1 = y + sights.EARS[0] + mm(6.2) * draw, y + sights.EARS[1] + mm(1.4) - mm(6.0) * draw
        e = mm(0.7)
        rings.append([(math.sin(a) * q, at, zc + math.cos(a) * q)
                      for at, q in ((y0, r_in), (y0, r - e), (y0 + e, r), (y1 - e, r), (y1, r - e), (y1, r_in))])
    verts = [[bm.verts.new(p) for p in ring] for ring in rings]
    for a, b in zip(verts, verts[1:] + verts[:1]):
        for i in range(6):
            j = (i + 1) % 6
            mesh._face(bm, (a[i], a[j], b[j], b[i]))


def _front_sight(bm):
    y, e = frame.FRONT_SIGHT_Y, mm(0.8)
    y0, y1, r = y - mm(10.2), y + mm(22.0), mm(9.4)
    turned(bm, [(y0, r - e), (y0 + e, r), (y1 - e, r), (y1, r - e)], BORE_Z, 28)
    mesh.slab(bm, ak_placed(sights.TOWER, (y, BORE_Z)), -mm(8.4), mm(8.4), mm(1.2), steps=1)
    mesh.slab(bm, ak_placed(sights.FOOT, (y, BORE_Z)), -mm(6.5), mm(6.5), mm(1.6), steps=2)
    _ears(bm, y)
    # the plunger that keeps the muzzle nut from turning
    z = BORE_Z + mm(9.9)
    mesh.cylinder(bm, (0, Y(19.6), z), (0, Y(30), z), mm(1.7), 10)


def _turned(name, build, material, **kw):
    return crease(made(name, build, material, 0.2, angle=TURNED, segments=1, **kw))


def build():
    steel = shading.BLUED
    _turned("Barrel", _barrel, steel)
    _turned("MuzzleNut", lambda bm: ak.muzzle_nut(bm, frame.MUZZLE_Y, BORE_Z, mm(4.95), NUT), steel)
    made("GasBlock", _gas_block, steel, 0.4, angle=50, merge=mm(0.2), segments=1, cut=_gas_block_cuts)
    made("GasTube", _gas_tube, steel, 0.2, angle=TURNED, sharp=32, segments=1, cut=_gas_tube_cuts)
    crease(made("BarrelBand", _band, steel, 0.2, angle=TURNED, segments=1), 40)
    _turned("CleaningRod", _rod, steel)
    y = frame.FRONT_SIGHT_Y
    made("FrontSight", _front_sight, steel, 0.25, angle=50, merge=mm(0.15), segments=1,
         cut=lambda bm: sights.tower_cuts(bm, y, BORE_Z, hood=(mm(9.6), mm(7.9)), gap=mm(3.9)))
    _turned("FrontSightPost", lambda bm: sights.post(bm, y, BORE_Z), steel, origin=(0.0, y, BORE_Z + sights.DRUM_UP))
