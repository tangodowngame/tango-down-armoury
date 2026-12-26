"""The butt pad on its adjuster. The plate draws out to the rear on two rods, and the pad slides up and down it
when the knob on its right is let go."""
from weapon_kit import mesh, shapes

from . import shading
from .frame import P, Y, Z, made, mm, pts

PLATE = [(62.8, 136.4, 0.8), (71.8, 136.4, 0.8), (70.4, 200, 60), (70.4, 270, 60), (71.4, 300, 6), (76.0, 314.4, 3), (88.6, 316.2, 0.8), (87.6, 328, 4), (83.0, 338.0, 1.2), (66.0, 338.0, 0.8),
         (63.4, 300, 60), (62.0, 220, 60)]
CARRIER = [(53.0, 135.4, 1.5), (62.0, 135.4, 0.8), (60.6, 200, 60), (61.0, 270, 60), (64.6, 336.6, 1.0), (52.0, 336.6, 1.0), (38, 300, 30), (36, 200, 30), (41, 146, 5)]
CARRIER_HALF = 18.6
RODS = [(222.0, 4.2, 134.0), (309.6, 4.0, 137.0)]  # row, radius, how far forward each reaches
KNOB, KNOB_R = (48.6, 227.0), 8.2
# the pad: row, its back edge's column, half its width in mm
PAD = [(134.4, 34.0, 14.0), (135.0, 28.6, 16.6), (137.0, 25.2, 18.2), (141.0, 22.4, 19.2), (147.0, 20.6, 19.8), (158.0, 18.8, 20.3), (178.0, 17.8, 20.8), (205.0, 17.4, 21.0), (235.0, 17.0, 21.0),
       (262.0, 16.2, 21.0), (288.0, 14.8, 20.9), (308.0, 13.5, 20.6), (322.0, 13.0, 20.2), (329.0, 13.4, 19.7), (333.0, 15.4, 18.8), (335.6, 19.0, 17.2), (336.8, 25.0, 14.4)]
FRONT = [(134, 51.0), (146, 45.0), (200, 41.2), (250, 41.4), (300, 44.0), (325, 47.0), (337, 51.0)]
HOLLOW, ROUND = 2.6, 7.0


def _plate(bm):
    mesh.slab(bm, pts(PLATE), -mm(20.0), mm(20.0), mm(1.4), steps=2, segs=4)


def _rods(bm):
    for row, r, c in RODS:
        shapes.turned(bm, [(Y(c), mm(r - 0.8)), (Y(c - 1.2), mm(r)), (Y(66), mm(r))], Z(row), 16)


def _pad_ring(row, back, half):
    """Seen from above: square where it meets its carrier, rounded behind and hollow across the shoulder."""
    z, y0, y1, x = Z(row), Y(shapes.lerp_line(FRONT, row)), Y(back), mm(half)
    r = min(mm(ROUND), (y1 - y0) * 0.7)
    deep = mm(HOLLOW) * min(1.0, (y1 - y0) / mm(16))
    side = [(x - mm(1.0), y0), (x, y0 + mm(1.0))]
    side += [(x - r + r * c, y1 - r + r * s) for c, s in ((1.0, 0.0), (0.924, 0.383), (0.707, 0.707), (0.383, 0.924), (0.0, 1.0))]
    side += [((x - r) * 0.55, y1 - deep * 0.7), (0.0, y1 - deep)]
    return [(u, v, z) for u, v in side] + [(-u, v, z) for u, v in reversed(side[:-1])]


def _pad(bm):
    mesh.slab(bm, pts(CARRIER), -mm(CARRIER_HALF), mm(CARRIER_HALF), mm(1.4), steps=2, segs=4)
    r, x = KNOB_R, CARRIER_HALF
    mesh.lathe(bm, [(-mm(1), mm(r - 1.6)), (mm(3.0), mm(r - 1.6)), (mm(3.6), mm(r - 0.4)), (mm(4.2), mm(r)), (mm(8.4), mm(r)), (mm(9.6), mm(r - 1.0)), (mm(10.0), mm(r - 2.6)), (mm(10.0), 0.0)],
               (-mm(x), *P(*KNOB)), (-1, 0, 0), 28)
    with mesh.material(1):
        mesh.loft(bm, [_pad_ring(*s) for s in PAD])


def build():
    plate = shapes.crease(made("ButtPlate", _plate, shading.STEEL, 0.2, (0.0, *P(67.0, 222.0)), 179, segments=1), 40)
    shapes.crease(made("ButtRods", _rods, shading.ROD, 0.2, angle=179, segments=1, parent=plate), 40)
    shapes.crease(made("ButtPad", _pad, [shading.STEEL, shading.RUBBER], 0.2, (0.0, *P(50.0, 236.0)), 179, segments=1, parent=plate), 44)
