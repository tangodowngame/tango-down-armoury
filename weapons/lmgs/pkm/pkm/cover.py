"""The feed cover, a stamping as long as the receiver that opens on a pin at its front; the flaps over
the belt's way in and out, and the rear sight that stands on it."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import across, crease, side_slab, stud, turned

from . import frame, shading
from .frame import B, FLAP_HINGE, HINGE, L, b, c, k, left, line, made, mm
from .shapes import along, block, hole, rod_barrels

FOOT = 78.2
# column, then the rows of the crown, the inner step, the outer step and the rib, and the crown's half width
LEVELS = [(239.5, 52.5, 57.6, 61.4, 70.0, 9.6), (311.0, 52.5, 57.6, 61.4, 70.0, 9.6), (317.0, 49.4, 54.2, 58.0, 69.8, 10.0),
          (323.5, 46.2, 50.4, 54.4, 67.0, 10.4), (350.0, 45.6, 49.6, 54.0, 61.4, 10.6), (366.0, 45.6, 49.4, 54.0, 60.6, 10.6)]
FRONT = [(371.0, 43.4, 48.6, 53.6, 62, 12.6), (417.0, 43.0, 48.4, 53.6, 62, 12.6), (431.5, 48.8, 52.4, 56.4, 63, 12.4),
         (440.0, 52.2, 55.0, 58.0, 64, 11.6), (443.4, 57.0, 59.0, 61.0, 65.4, 10.4)]
WING = mm(42.0)
OPEN_IN = (370.2, 437.6)  # the columns the belt comes in between
FLAP_ANGLE = 36.0  # from hanging, resting over the belt
SIGHT_HALF = mm(9.6)


def _section(level, frame_=B, inset=0.0):
    """The stamping cut across, foot to foot over the crown: (x, z)."""
    _, crown, inner, outer, rib, half = level
    r = [(18.0, FOOT), (18.4, FOOT - 2.4), (18.4, rib + 3.6), (19.5, rib + 1.8), (19.5, rib - 0.8), (18.2, rib - 3.0),
         (18.0, min(outer + 2.4, rib - 3.2)), (16.8, outer), (14.2, outer - 1.0), (half + 2.4, inner), (half + 1.6, crown + 1.2),
         (half - 0.6, crown)]
    side = [(-mm(x), frame_.Z(row)) for x, row in r]
    loop = side + [(-x, z) for x, z in reversed(side)]
    return mesh.offset(loop, inset) if inset else loop


def _tail(z):
    """The column of the cover's sloping rear end at a height."""
    rows = [(FOOT, 217.4), (68.0, 217.8), (57.0, 229.0), (52.0, 236.4)]
    row = B.grip_row - z / B.px(1)
    for (r0, c0), (r1, c1) in zip(rows, rows[1:]):
        if row >= r1:
            return c0 + (c1 - c0) * max(0.0, r0 - row) / (r0 - r1)
    return rows[-1][1]


def _shell(bm):
    first = LEVELS[0]
    rings = [[(x, B.Y(_tail(z)) - mm(ahead), z) for x, z in _section(first, inset=mm(inset))]
             for inset, ahead in ((1.2, 0.0), (0.35, 0.4), (0.0, 1.4))]
    rings += [[(x, B.Y(level[0]), z) for x, z in _section(level)] for level in LEVELS + FRONT]
    mesh.loft(bm, rings)
    # the wing over the belt on the right, its raised box and its two ends
    x0 = -mm(14)
    mesh.slab(bm, b([(367.4, 51.0, 0.3), (440.4, 51.0, 0.3), (440.4, 53.0, 0.3), (367.4, 53.0, 0.3)]), -WING, x0, mm(0.6),
              steps=1)
    box = []
    for x, row, grow in ((-13, 45.2, 0.0), (-29, 45.8, 0.0), (-31.6, 46.6, 0.4), (-34.6, 51.4, 2.4)):
        c0, c1 = 382.0 - grow, 414.0 + grow
        ring = [(c0, 52.0, 0.5), (c0, row, 2.2), (c1, row, 2.2), (c1, 52.0, 0.5)]
        box.append([(mm(x), y, z) for y, z in mesh.fillet(b(ring), 0.0, 3)])
    mesh.loft(bm, box)
    # the front one stands outside the receiver's ear
    for c0, c1, x, low, foot in ((368.6, 370.6, -15, 57.2, 55.0), (437.2, 439.2, -23.6, 66.0, 56.0)):
        y0, y1 = sorted((B.Y(c0), B.Y(c1)))
        end = [(x, 52), (-41.4, 52), (-40, foot), (-27, low), (x, low)]
        mesh.extrude_y(bm, [(mm(x), B.Z(row)) for x, row in end], y0, y1)
    for s in (1, -1):
        # the ears of the hinge
        side_slab(bm, s, k([(896, 82, 4), (898, 62, 6), (906, 52, 5), (918, 53, 5), (922, 64, 5), (916, 82, 4)]), mm(12),
                  mm(19.0), mm(0.7))
    # the frame of the flap on the left, where the empty belt leaves
    side_slab(bm, 1, left([(389, 88.6, 1), (439, 88.6, 1), (439, 111, 3), (389, 111, 3)]), mm(15), mm(20.0), mm(0.7))


def _shell_cuts(bm):
    hole(bm, B, 224, 313, 64, 90, -mm(14.6), mm(14.6))
    hole(bm, B, 240, 311, 56.4, 66, -mm(10), mm(10))
    hole(bm, B, 321, 433.5, 55.6, 90, -mm(14.6), mm(14.6))
    hole(bm, B, *OPEN_IN, 54.0, 90, -mm(60), -mm(8))
    # the front corners swing down past the receiver
    hole(bm, B, 431, 450, 76.2, 90, -mm(30), mm(30))
    # room for the rims behind the wing, and for the barrel through the front
    hole(bm, B, 362.0, 372, 57.8, 90, -mm(60), -mm(8))
    arch = [(mm(15.8) * math.cos(a), mm(17.6) * math.sin(a)) for a in (math.pi * i / 12 for i in range(24))]
    mesh.loft(bm, [[(x, B.Y(col), frame.BORE_Z + z) for x, z in arch] for col in (425, 450)])
    hole(bm, L, 396, 432, 92.5, 107, mm(10), mm(30))
    # the panel pressed into the crown
    c = [(-mm(8.4), B.Y(374)), (mm(8.4), B.Y(374)), (mm(8.4), B.Y(405)), (-mm(8.4), B.Y(405))]
    ring = mesh.fillet([(*p, mm(3)) for p in c], 0.0, 3)
    z = B.Z(43.2) - mm(1.0)
    sides = ((mesh.offset(ring, mm(0.8)), z), (mesh.offset(ring, -mm(0.9)), z + mm(1.7)))
    mesh.loft(bm, [[(x, y, h) for x, y in r] for r, h in sides])


def _pawls(bm):
    """The feed lever and pawl under the cover."""
    block(bm, B, 330, 432, 54.4, 57.6, mm(3), mm(9.6), mm(0.8))
    block(bm, B, 383, 414, 54.4, 58.2, -mm(26), -mm(4), mm(0.8))
    block(bm, B, 374, 379, 52.4, 57.6, -mm(36), mm(2), mm(0.6))


def _fittings(bm):
    x, z = FLAP_HINGE
    along(bm, B, 365.2, 442.6, x, z, mm(1.2), 8)
    rod_barrels(bm, B, ((366.4, 376), (430.5, 441.4)), x, z, mm(2.1))
    # the spring wound on the pin
    y0, y1, turns = B.Y(415), B.Y(394), 10
    step = (y1 - y0) / turns
    spring = [(y0, mm(1.5))]
    for i in range(turns):
        spring += [(y0 + step * (i + 0.5), mm(2.3)), (y0 + step * (i + 1), mm(1.7))]
    turned(bm, spring, z, 6, x=x)
    # rivets on the crown and the front slope
    for col, row, xs in ((331, 45.7, (-7, 0, 7)), (336, 45.7, (-4, 4)), (359, 45.6, (-6, 6)), (411.0, 43.2, (-6,))):
        for dx in xs:
            _dome(bm, mm(dx), B.P(col, row), (0, 0, 1), 1.9)
    slope = B.P(426.5, 47.0)
    for dx in (-7, 7):
        _dome(bm, mm(dx), slope, (0, -0.62, 0.78), 2.4)
    for s in (1, -1):
        stud(bm, s, mm(19.4), B.P(226.6, 69.6), mm(2.4), mm(1.3), 10)
    # the button that lets the cover go
    block(bm, B, 219.8, 228, 57.4, 66.4, -mm(4.2), mm(4.2), mm(0.8))
    block(bm, B, 218.6, 222.4, 56.4, 63.0, -mm(6.4), mm(6.4), mm(0.7))


def _dome(bm, x, at, axis, r):
    mesh.lathe(bm, [(-mm(0.8), mm(r)), (mm(0.6), mm(r)), (mm(1.4), mm(r * 0.65))], (x, *at), axis, 8)


def _flap(bm):
    """The spring flap that keeps dirt out of the belt's way in: a plate with a rolled lip."""
    x0, z0 = FLAP_HINGE
    a = math.radians(FLAP_ANGLE)
    d, n = (-math.sin(a), -math.cos(a)), (-math.cos(a), math.sin(a))

    def at(u, v):
        return x0 + d[0] * mm(u) + n[0] * mm(v), z0 + d[1] * mm(u) + n[1] * mm(v)

    def plate(c0, c1, line):
        y0, y1 = sorted((B.Y(c0), B.Y(c1)))
        mesh.extrude_y(bm, [at(u, v) for u, v in line], y0, y1)
    plate(369, 438.6, [(1.0, -0.8), (26.5, -0.8), (26.5, 0.8), (1.0, 0.8)])
    rings = []
    for grow, v in ((0.0, 0.4), (0.0, 1.4), (-1.0, 2.2)):
        ring = mesh.fillet([(375 - grow, 6 - grow), (433 + grow, 6 - grow), (433 + grow, 20.5 + grow), (375 - grow, 20.5 + grow)],
                           1.6, 2)
        rings.append([(at(u, v)[0], B.Y(col), at(u, v)[1]) for col, u in ring])
    mesh.loft(bm, rings)
    lip = at(27.0, 0.6)
    along(bm, B, 367.8, 439.8, lip[0], lip[1], mm(2.5), 12)
    rod_barrels(bm, B, ((376.6, 393.4), (415.6, 430)), x0, z0, mm(2.1))


LEFT_HINGE = (mm(21.2), L.Z(90.4))


def _exit_flap(bm):
    """The smaller flap on the left, where the empty belt leaves."""
    side_slab(bm, 1, left([(394, 91.0, 0.6), (434, 91.0, 0.6), (434, 108.6, 2), (394, 108.6, 2)]), mm(20.2), mm(21.6), mm(0.5))
    side_slab(bm, 1, left([(397.5, 94.0, 1.5), (430.5, 94.0, 1.5), (430.5, 106.0, 1.5), (397.5, 106.0, 1.5)]), mm(21.4),
              mm(22.8), mm(0.8))
    along(bm, L, 391, 437, *LEFT_HINGE, mm(1.2), 8)
    rod_barrels(bm, L, ((393, 405), (406, 420), (421, 435)), *LEFT_HINGE, mm(1.9))


def _base(bm):
    """The rear sight's base, with a cheek up each side of the leaf."""
    outline = [(268.4, 54.6, 0), (268.4, 45.2, 1.5), (272.5, 42.2, 2.5), (279, 42.6, 3), (313.5, 50.2, 1), (313.5, 54.6, 0)]
    mesh.slab(bm, b(outline), -SIGHT_HALF, SIGHT_HALF, mm(1.0), steps=1)
    # the guard behind the windage head: a plate across the cover with its ends turned back
    y = B.Y(328.8)
    path = mesh.fillet([(-mm(21.2), y + mm(7.5)), (-mm(21.2), y), (mm(21.2), y), (mm(21.2), y + mm(7.5))], mm(4.5), 4,
                       closed=False)
    plate = mesh.strip(path, mm(1.7))
    mesh.loft(bm, [[(x, u, z) for x, u in plate] for z in (B.Z(43.6), B.Z(33.6), B.Z(33.2))])
    block(bm, B, 317, 329.2, 43.8, 48.4, -mm(14.6), mm(14.6), mm(0.8))


def _base_cuts(bm):
    hole(bm, B, 270.8, 316, 38, 47.6, -mm(7.5), mm(7.5))
    hole(bm, B, 270.8, 277, 46, 50.6, -mm(7.5), mm(7.5))
    across(bm, B.P(275.4, 46.4), mm(1.7), -mm(15), mm(15), 12)


LEAF = [(272.2, 45.0, 1), (318.6, 38.2, 0.3), (320.6, 38.0, 0.3), (320.6, 40.4, 0.3), (272.4, 47.6, 1)]


def _leaf(bm):
    mesh.slab(bm, b(LEAF), -mm(7.0), mm(7.0), mm(0.35), steps=1)
    # the windage head: a drum across the leaf's end with the notch plate on it
    y, z = B.P(323.6, 39.4)
    for s in (1, -1):
        mesh.lathe(bm, [(0, mm(4.2)), (mm(9), mm(4.2)), (mm(9.4), mm(3.4)), (mm(10.4), mm(3.4)), (mm(10.8), mm(4.9)),
                        (mm(14.6), mm(4.9)), (mm(15.2), mm(4.3))], (0, y, z), (s, 0, 0), 12)
    mesh.slab(bm, b([(321.2, 40, 0), (321.2, 33.4, 0.4), (323.6, 32.6, 0.4), (324.8, 34, 0.4), (324.8, 40, 0)]), -mm(7.4),
              mm(7.4), mm(0.4), steps=1)


def _leaf_cuts(bm):
    y0, y1 = sorted((B.Y(319), B.Y(327)))
    z = B.Z(32.6)
    mesh.extrude_y(bm, [(-mm(1.0), z + mm(2)), (-mm(0.9), z - mm(2.2)), (mm(0.9), z - mm(2.2)), (mm(1.0), z + mm(2))], y0, y1)


def _slider(bm):
    y, z = B.P(312.6, 40.4)
    block(bm, B, 309.6, 315.6, 38.0, 43.0, -mm(8.6), mm(8.6), mm(0.6))
    for s in (1, -1):
        r = mm(4.7)
        mesh.lathe(bm, [(0, r - mm(0.6)), (mm(0.4), r), (mm(5.4), r), (mm(6.2), r - mm(0.7)), (mm(6.4), r * 0.4)],
                   (s * mm(8.4), y, z), (s, 0, 0), 16)


def build():
    steel, blued = shading.COVER, shading.BLUED
    at = (0.0, *HINGE)
    cover = made("FeedCover", _shell, steel, 0.3, at, segments=1, cut=_shell_cuts, merge=mm(0.12), sharp=30.0)
    crease(made("CoverFittings", _fittings, shading.WORN, 0.2, at, 179.0, segments=1, parent=cover), 40)
    crease(made("FeedPawls", _pawls, shading.CARRIER, 0.3, at, 179.0, segments=1, parent=cover), 38)
    crease(made("PortCover", _flap, shading.STEEL, 0.2, (FLAP_HINGE[0], B.Y(403.5), FLAP_HINGE[1]), 179.0, segments=1,
                parent=cover), 35)
    crease(made("ExitCover", _exit_flap, shading.STEEL, 0.2, (LEFT_HINGE[0], L.Y(414), LEFT_HINGE[1]), 179.0, segments=1,
                parent=cover), 35)
    made("RearSight", _base, shading.STEEL, 0.25, at, segments=1, cut=_base_cuts, sharp=38.0, parent=cover)
    leaf = made("RearSightLeaf", _leaf, shading.LEAF, 0.2, (0.0, *B.P(275.4, 46.4)), segments=1, cut=_leaf_cuts, sharp=38.0,
                parent=cover)
    crease(made("RearSightSlider", _slider, blued, 0.2, (0.0, *B.P(312.6, 40.4)), 179.0, segments=1, parent=leaf), 35)
