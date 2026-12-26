"""The barrel with its grenade collar and flash hider, the gas parts over it and the steel frame
and clips that hold the handguard's cover."""
import math

from weapon_kit import mesh
from weapon_kit.maker import TURNED

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts, section

BORE_R = mm(2.85)
HIDER_BORE = mm(6.6)
SLOTS, SLOT_AT = 5, 18.0
GAS_Z = Z(202)


def _lathe(bm, stations, segs=20, z=None):
    """stations: (picture column, radius in mm), muzzle first."""
    y0 = Y(stations[0][0])
    mesh.lathe(bm, [(Y(c) - y0, mm(r)) for c, r in stations], (0, y0, frame.BORE_Z if z is None else z), (0, 1, 0), segs, closed=True)


def _barrel(bm):
    breech = frame.MUZZLE_COL - frame.BARREL / frame.px(1)
    y0 = Y(1914)
    line = [(1700, 0), (1700, 2.85), (1912, 2.85), (1914, 3.2), (1914, 6.0), (1912, 6.4), (1660, 6.7), (1429, 6.8), (1428, 8.6),
            (1084, 9.6), (breech, 9.6), (breech, 0)]
    mesh.lathe(bm, [(Y(c) - y0, mm(r)) for c, r in line], (0, y0, frame.BORE_Z), (0, 1, 0), 20)


def _collar(bm):
    _lathe(bm, [(1826, 6.5), (1826, 8.2), (1821, 8.8), (1813, 10.6), (1799, 10.7), (1793, 9.8), (1788, 7.8), (1788, 6.5)])


def _hider(bm):
    _lathe(bm, [(1998, 8.6), (1998, 9.4), (1996.5, 10.0), (1990, 10.6), (1978, 10.6), (1972, 10.1), (1912, 10.1), (1910, 10.5), (1880, 10.5),
                (1874, 9.9), (1871, 8.8), (1869, 8.4), (1829, 8.4), (1827, 7.7), (1824, 7.7), (1824, 6.2), (1908, 6.2), (1912, 6.6), (1990, 6.6)], 20)


def _hider_cuts(bm):
    z, w = frame.BORE_Z, mm(2.7)
    slot = mesh.fillet([(Y(1983), -w), (Y(1919), -w), (Y(1919), w), (Y(1983), w)], w * 0.97, segs=2)
    for k in range(SLOTS):
        with mesh.transformed(bm, mesh.about((0, 0, z), (0, 1, 0), 360 * k / SLOTS - SLOT_AT)):
            mesh.prism(bm, [(y, z + h) for y, h in slot], -mm(14), -mm(4.5))
    t = math.radians(225)
    d = (math.cos(t), math.sin(t))
    mesh.cylinder(bm, (d[0] * mm(7), Y(1811), z + d[1] * mm(7)), (d[0] * mm(13), Y(1811), z + d[1] * mm(13)), mm(1.0), 8)


BLOCK = section((12.0, 232), (12.0, 173), (9.6, 166), (7.0, 161), (10.0, 153), (10.0, 145.5))


def _block(bm):
    """The gas block's top, with the dovetail the front sight slides on."""
    mesh.extrude_y(bm, BLOCK, Y(1478.5), Y(1433))


def _plug(bm):
    """The regulator, its lever end showing over the handguard."""
    z = Z(195.7)
    mesh.lathe(bm, [(0, 0), (0, mm(1.5)), (mm(0.6), mm(2.0)), (mm(6.2), mm(2.0)), (mm(6.2), 0)], (0, Y(1499.5), z), (0, 1, 0), 14)
    mesh.lathe(bm, [(0, 0), (0, mm(3.4)), (mm(0.6), mm(4.0)), (mm(8), mm(4.0)), (mm(8), 0)], (0, Y(1487), Z(198)), (0, 1, 0), 16)


def _gas(bm):
    line = [(1445, 0.1), (1445, 5.7), (1352, 5.7), (1350, 5.3), (1349, 3.9), (1292, 3.9)]
    for k in range(5):  # the return spring
        c = 1290 - 17 * k
        line += [(c, 4.1), (c - 4, 5.3), (c - 9, 5.3), (c - 13, 4.1)]
    line += [(1194, 3.9), (1074, 3.9), (1074, 0.1)]
    _lathe(bm, line, 10, GAS_Z)


SIDE = [(1080, 185), (1107, 184.5), (1119, 178.5), (1129, 175), (1137, 174), (1149, 174), (1149, 207), (1418, 207),
        (1424, 204), (1427, 196), (1431, 196), (1431, 209), (1427, 215), (1419, 218), (1080, 218)]
WEB = [(1080, 185), (1107, 184.5), (1119, 178.5), (1129, 175), (1137, 174), (1149, 174), (1149, 177), (1138, 177),
       (1131, 178.5), (1120, 182.5), (1108, 188.5), (1080, 189)]
CLIP = ((16.5, 199), (19.2, 199), (19.4, 213), (26.4, 219), (27.0, 222), (27.0, 233), (25.6, 238), (22.0, 241.5), (21.0, 239.5),
        (25.3, 232), (25.3, 221), (17.5, 215.5), (16.5, 213.5))
CLIPS = ((1126, 1173.5), (1344, 1390.5))


def _frame(bm):
    for side in (1, -1):
        x0, x1 = sorted((side * mm(12.4), side * mm(14.2)))
        mesh.prism(bm, [P(*p) for p in SIDE], x0, x1)
    mesh.prism(bm, [P(*p) for p in WEB], -mm(13), mm(13))


def _frame_cuts(bm):
    hole = pts((1102, 193, 1.6), (1103, 187, 1.6), (1112, 185, 1), (1124, 181.5, 3), (1141, 181.5, 3.4), (1143, 193, 3))
    mesh.slab(bm, hole, -mm(20), mm(20), 0.0)


def _clips(bm):
    for a, b in CLIPS:
        mesh.extrude_y(bm, [(-mm(x), Z(r)) for x, r in CLIP], Y(b), Y(a))
        c = (a + b) / 2
        mesh.lathe(bm, [(-mm(1), 0), (-mm(1), mm(2.0)), (mm(1.0), mm(2.0)), (mm(1.5), mm(1.3)), (mm(1.5), 0)],
                   (-mm(19.3), *P(c, 208)), (-1, 0, 0), 12)


def _screw(bm):
    """The cross screw at the bottom of the hole in the handguard's side."""
    at = P(1469, 296)
    mesh.lathe(bm, [(0, 0), (0, mm(4.6)), (mm(2.0), mm(4.6)), (mm(2.6), mm(4.0)), (mm(2.6), 0)], (-mm(18.5), *at), (-1, 0, 0), 14)


def _screw_cuts(bm):
    y, z = P(1469, 296)
    slot = [(y - mm(6), z - mm(5)), (y - mm(5), z - mm(6)), (y + mm(6), z + mm(5)), (y + mm(5), z + mm(6))]
    mesh.prism(bm, slot, -mm(24), -mm(20.2))


def _swivel(bm):
    """The left sling swivel, folded up against the handguard."""
    x0, x1 = mm(26.2), mm(28.4)
    line = [P(1457, 308), P(1431, 262)]
    mesh.slab(bm, [(y, z, mm(3.0)) for y, z in mesh.strip(line, mm(9.6))], x0, x1, mm(0.6), steps=1, segs=4)
    mesh.sweep(bm, [(mm(27.3), *P(1441, 268)), (mm(27.3), *P(1426, 240)), (mm(27.3), *P(1410, 247)), (mm(27.3), *P(1428, 279))], mm(1.6), 8)
    mesh.cylinder(bm, (mm(17), *P(1457, 303)), (mm(29.6), *P(1457, 303)), mm(3.0), 14)


def build():
    from . import furniture
    made("Barrel", _barrel, shading.PHOSPHATE, 0.3, angle=TURNED, sharp=30, segments=1, cut=_none)
    made("GrenadeCollar", _collar, shading.PHOSPHATE, 0.3, angle=TURNED, sharp=30, segments=1, cut=_none)
    made("FlashHider", _hider, shading.PHOSPHATE, 0.3, (0.0, frame.MUZZLE_Y, frame.BORE_Z), TURNED, sharp=34, segments=1, cut=_hider_cuts)
    made("GasBlock", _block, shading.PHOSPHATE, 0.4, segments=1)
    made("GasRegulator", _plug, shading.BARE, 0.2, segments=1, angle=TURNED)
    made("GasParts", _gas, shading.PHOSPHATE, 0.2, angle=TURNED, sharp=30, segments=1, cut=_none)
    made("CoverFrame", _frame, shading.STEEL, 0.25, segments=1, cut=_frame_cuts)
    made("CoverClips", _clips, shading.STEEL, 0.25, furniture.HINGE, segments=1, parent=_ob("TopCover"))
    made("GuardScrew", _screw, shading.PHOSPHATE, 0.2, segments=1, cut=_screw_cuts)
    made("SlingSwivel", _swivel, shading.PHOSPHATE, 0.2, (mm(27), *P(1457, 303)), segments=1)


def _ob(name):
    import bpy
    return bpy.data.objects[frame.PREFIX + "_" + name]


def _none(bm):
    """No cut: a far-off cutter only so that the turned part keeps marked creases."""
    mesh.box(bm, (1, 1, 1), (1.01, 1.01, 1.01))
