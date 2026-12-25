"""The heavy barrel, its brake, and the sight block clamped on behind it."""
from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import across, crease, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, BREECH_Y, Y, Z, made, mm, pts

BORE = mm(3.9)
PROFILE = [(1420, 9.8), (815, 9.95), (800, 10.1), (780, 10.9), (757, 12.4), (735, 14.2), (731, 14.45), (700, 14.45)]
BRAKE = [(1446, 10.9), (1447, 11.4), (1478.5, 11.4), (1482.5, 10.4), (1484.6, 8.4), (1485, 7.6)]
CHAMBER, EXIT = mm(7.6), mm(4.6)
CHAMBER_COLS = (1457.0, 1479.0)
WINDOW = (143.0, 157.0)
PORTS = ((1462.5, 1469.6, 0.0), (1472.4, 1476.6, 2.2))  # and how far each leans forward on its way in
BLOCK = [(6.4, 15.2), (12.4, 9.4), (12.4, -7.2), (8.4, -12.4)]
LUG = [(1421.6, 157, 0), (1421.6, 164, 1), (1430, 172.6, 1.5), (1439, 172.6, 2), (1448, 163.6, 1), (1448, 157, 0)]
CLAMP_SCREW = (1435.8, 168.0)


def _barrel(bm):
    end = frame.BARREL_END
    line = [(end, BORE), (end, mm(7.0)), (Y(1440), mm(7.0)), (Y(1439.8), mm(9.8))]
    line += [(Y(c), mm(r)) for c, r in PROFILE] + [(Y(699.5), mm(12.0)), (BREECH_Y, mm(12.0)), (BREECH_Y, BORE)]
    turned(bm, line, BORE_Z, 36, closed=True)


def _brake(bm):
    c0, c1 = CHAMBER_COLS
    line = [(Y(c), mm(r)) for c, r in BRAKE]
    line += [(Y(1485), EXIT + mm(0.8)), (Y(1484), EXIT), (Y(c1), EXIT), (Y(c1), CHAMBER), (Y(c0), CHAMBER),
             (Y(c0), mm(7.4)), (Y(1446), mm(7.4))]
    turned(bm, line, BORE_Z, 36, closed=True)


def _brake_cuts(bm):
    r0, r1 = WINDOW
    for c0, c1, lean in PORTS:
        for side in (1, -1):
            rings = []
            for x, d in ((mm(4.5), lean), (mm(13), 0.0)):
                flat = mesh.fillet(pts([(c0 + d, r0, 1.3), (c1 + d, r0, 1.3), (c1 + d, r1, 1.3), (c0 + d, r1, 1.3)]), 0.0, 3)
                rings.append([(side * x, y, z) for y, z in flat])
            mesh.loft(bm, rings)


def _block(bm):
    sec = [(x, z) for x, z in BLOCK] + [(-x, z) for x, z in reversed(BLOCK)]
    rings = [[(mm(x * k), Y(c), BORE_Z + mm(z * k)) for x, z in sec]
             for c, k in ((1420.4, 0.93), (1422, 1.0), (1445.6, 1.0), (1449.4, 0.93))]
    mesh.loft(bm, rings)
    mesh.slab(bm, pts(LUG), -mm(7.6), mm(7.6), mm(0.8), steps=1)
    at = frame.P(*CLAMP_SCREW)
    mesh.lathe(bm, [(-mm(1), mm(3.6)), (mm(1.6), mm(3.6)), (mm(2.0), mm(3.2)), (mm(2.0), mm(1.7)), (mm(0.6), mm(1.5))],
               (-mm(7.6), *at), (-1, 0, 0), 14)
    across(bm, at, mm(3.2), mm(7), mm(9.0), 12, mm(0.4))


def _block_cuts(bm):
    mesh.box(bm, (-mm(0.7), Y(1452), Z(180)), (mm(0.7), Y(1415), Z(160)))
    # the dovetail for a front sight
    z = BORE_Z + mm(15.2)
    y0, y1 = Y(1439), Y(1429)
    mesh.prism(bm, [(y0 + mm(0.9), z + mm(1)), (y0 - mm(0.4), z - mm(2.3)), (y1 + mm(0.4), z - mm(2.3)),
                    (y1 - mm(0.9), z + mm(1))], -mm(20), mm(20))


def build():
    dark = shading.PHOSPHATE
    crease(made("Barrel", _barrel, dark, 0.2, angle=TURNED, segments=1))
    made("MuzzleBrake", _brake, dark, 0.2, (0.0, frame.MUZZLE_Y, BORE_Z), TURNED, sharp=34, segments=1, cut=_brake_cuts)
    made("SightBlock", _block, dark, 0.3, angle=40, merge=mm(0.14), segments=1, cut=_block_cuts)
