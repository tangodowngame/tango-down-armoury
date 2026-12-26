"""The two barrels, cut square at 305 mm, with their ribs and the lumps that hook on the hinge pin; the
extractor between the chambers; and the two shells. All of it turns on the hinge pin."""
import math

from weapon_kit import mesh
from weapon_kit.mesh import Vector
from weapon_kit.shotgun import shell

from . import frame, shading
from .frame import BORE_Z, BREECH_Y, PIN, made, mm

SPACING = mm(14.25), mm(12.5)  # half the distance between the bores, at the breech and at the cut
PARALLEL = mm(63.0)
OUTSIDE = [(0, 13.0), (61.8, 12.75), (62.1, 12.35), (62.7, 12.35), (63.0, 12.6), (100, 12.0), (150, 11.55),
           (200, 11.2), (250, 10.9), (305, 10.7)]
GAP = mm(0.25)
BORE = mm(9.25)
INSIDE = [(0, 10.6), (70, 10.6), (84, 9.25), (305, 9.25)]
FLAT = frame.P(384.0, 41.3)[1] - BORE_Z + mm(0.15)  # the flats under the barrels, from the bores
RIB = mm(14.2), mm(12.2)
PLUG = mm(287.0)
WELL = (mm(10.0), -mm(11.2), mm(3.0), mm(8.2))  # the extractor: half width, bottom, top, depth
ROD = (-mm(7.0), mm(2.6), mm(27.0))
SLACK = mm(0.15)
PAST = mm(8.0)


def spacing(d):
    """The chambers lie level with one another; in front of them the bores draw together."""
    return SPACING[0] + (SPACING[1] - SPACING[0]) * max(0.0, d - PARALLEL) / (frame.BARREL - PARALLEL)


def tube(bm, side, line, segs, extra=0.0):
    """A solid turned about one bore: `line` is (distance from the breech, radius) in millimetres."""
    rings = []
    for d, r in line:
        c = Vector((side * spacing(mm(d)), BREECH_Y - mm(d), BORE_Z))
        rings.append([tuple(c + Vector((math.cos(a), 0, math.sin(a))) * (mm(r) + extra))
                      for a in (2 * math.pi * k / segs for k in range(segs))])
    mesh.loft(bm, rings)


def _ran_on(line, back=8.0, on=8.0):
    return [(line[0][0] - back, line[0][1])] + line[1:-1] + [(line[-1][0] + on, line[-1][1])]


def _along(bm, sections):
    """A bar whose (x, z) section changes along the barrels; z is from the bores."""
    mesh.loft(bm, [[(x, BREECH_Y - d, BORE_Z + z) for x, z in s] for d, s in sections])


def _ribs(bm):
    top, low = [], []
    for d, high, r in ((-PAST, RIB[0], mm(13.0)), (frame.BARREL + PAST, RIB[1], mm(10.7))):
        top.append((d, [(-mm(5.6), high - mm(5.2)), (mm(5.6), high - mm(5.2)), (mm(4.1), high), (mm(2.0), high - mm(0.35)),
                        (-mm(2.0), high - mm(0.35)), (-mm(4.1), high)]))
        low.append((d, [(-mm(6.6), mm(1.6) - r), (mm(6.6), mm(1.6) - r), (mm(4.6), mm(4.6) - r), (-mm(4.6), mm(4.6) - r)]))
    _along(bm, top)
    _along(bm, low)
    web = [(-mm(7), -mm(7)), (mm(7), -mm(7)), (mm(7), mm(9.8)), (-mm(7), mm(9.8))]
    _along(bm, [(-PAST, web), (PLUG, web)])


def _pin(y, z):
    return PIN[0] + mm(y), PIN[1] + mm(z)


def _lumps(bm):
    """The block between the barrels at the breech, and under it the hook and the rear lump."""
    block = [(-mm(16.5), FLAT), (mm(16.5), FLAT), (mm(16.5), 0.0), (-mm(16.5), 0.0)]
    _along(bm, [(-PAST, block), (mm(46), block)])
    hook = [_pin(5.5 * math.cos(a), 5.5 * math.sin(a)) for a in (math.radians(125 - 175 * k / 9) for k in range(10))]
    mesh.slab(bm, [_pin(27, 20), _pin(27, 2), _pin(22.5, -4.8), _pin(6.5, -4.8), *reversed(hook), _pin(-3.3, 8), _pin(-3.3, 20)],
              -mm(7), mm(7), mm(0.5), steps=1)
    mesh.slab(bm, [_pin(30.5, 20), _pin(31, 5.5), _pin(33, 3), _pin(37, 3.6), _pin(38, 20)], -mm(7), mm(7), mm(0.5), steps=1)


def _barrels(bm):
    for side in (1, -1):
        tube(bm, side, _ran_on(OUTSIDE), 44)
    _ribs(bm)
    _lumps(bm)


def _box(bm, x, d0, d1, z0, z1):
    mesh.box(bm, (-x, BREECH_Y - d1, BORE_Z + z0), (x, BREECH_Y - d0, BORE_Z + z1))


def _ends(bm):
    """Squares off both ends, and planes the flats that lie on the action."""
    _box(bm, mm(60), -mm(30), GAP, -mm(24.7), mm(40))
    _box(bm, mm(60), frame.BARREL, frame.BARREL + mm(30), -mm(40), mm(40))
    for s in (1, -1):
        x = sorted((s * mm(7.8), s * mm(60)))
        mesh.box(bm, (x[0], BREECH_Y - mm(54), BORE_Z - mm(30)), (x[1], BREECH_Y + mm(1), BORE_Z + FLAT))


def _well(bm):
    half, low, high, deep = WELL
    _box(bm, half + SLACK, -mm(3), deep + SLACK, low - SLACK, high + SLACK)


def _rod(bm, slack=0.0):
    deep, (z, r, reach) = WELL[3], ROD
    mesh.cylinder(bm, (0, BREECH_Y - deep + mm(1), BORE_Z + z), (0, BREECH_Y - reach - slack, BORE_Z + z), r + slack, 14)


def _rod_hole(bm):
    _rod(bm, SLACK)


def _bores(bm):
    for side in (1, -1):
        tube(bm, side, _ran_on(INSIDE), 36)


def _rims(bm):
    for side in (1, -1):
        tube(bm, side, [(-6, 11.6), (2.6, 11.6)], 36)


def _extractor(bm):
    half, low, high, deep = WELL
    _box(bm, half, GAP + mm(0.05), deep, low, high)
    _rod(bm)


def _chambers(bm):
    for side in (1, -1):
        tube(bm, side, [(-6, 11.6), (2.6, 11.6), (2.6, 10.6), (40, 10.6)], 36)


def shell_at(side):
    return side * spacing(0.0), BREECH_Y - mm(0.45), BORE_Z


def build():
    origin = (0.0, *PIN)
    barrels = made("Barrels", _barrels, shading.BLUED, 0.3, origin, merge=mm(0.05), sharp=32, first=(_ends, _bores, _rims, _rod_hole), cut=_well)
    made("Extractor", _extractor, shading.BRIGHT, 0.2, (0.0, BREECH_Y, BORE_Z), merge=mm(0.05), sharp=32, parent=barrels, cut=_chambers)
    for side, name in ((1, "Left"), (-1, "Right")):
        at = shell_at(side)
        made("Shell" + name, shell.build(at, 28), [shading.BRASS, shading.HULL], 0.2, at, angle=179.0, parent=barrels)
    return barrels
