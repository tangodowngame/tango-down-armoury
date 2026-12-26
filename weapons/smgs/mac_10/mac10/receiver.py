"""The two pressed boxes: the lower with its magazine housing and trigger guard, the upper that slides
into it, and the rear sight, pins and grip."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import fuse, plan
from weapon_kit.shapes import across

from . import frame, shading
from .frame import BORE_Z, FLOOR, FRONT, HALF, P, REAR, SHEET, TOP, UPPER, WELL, Y, Z, made, mm, pts

BEND = 2.2  # mm, the pressed corners
# the lower in side view: its rear rises above the upper, and its edge slants down over it
REAR_TOP, EAR = (88.5, 64.4), (158.0, 56.0)
EDGE = ((262, 156, 2.5), (417, 156, 1.2), (423, 151, 1.2), (683.5, 151, 3.6), (683.5, 230, 1.0))

WELL_FRONT, WELL_BACK = Y(397, WELL), Y(281, WELL)
WELL_FOOT = Z(475, WELL)
WELL_INNER = (Y(393, WELL), Y(290.6, WELL), mm(13.15))
# the lump low on the housing's right: its columns, foot and top, and how far out it swells
LUMP = (302.0, 348.0, 472.6, 384.5)
LUMP_OUT = mm(17.9)

GUARD = ((401, 232.3, 0), (401.2, 300, 6.8), (423, 313, 5.0), (530.4, 321.4, 17.0), (530.4, 232.3, 0))
GUARD_THICK, GUARD_HALF = mm(2.8), mm(6.3)

# holes through the lower's sides: the pin's middle, radius on the right and left
HOLES = ((frame.REAR_PIN, 2.6, 2.4), (frame.TRIGGER, 2.8, 2.3), (frame.SELECTOR, 4.3, 4.3), (frame.TAKEDOWN, 5.0, 4.5))

PORT = ((289.5, 81, 2.2), (405.5, 81, 2.2), (405.5, 150.3, 2.2), (289.5, 150.3, 2.2))
RIBS = (mm(48.1), mm(36.8))  # their heights over the lower's floor, read off the left side
RIB_ENDS, RIB_HALF, RIB_OUT = (FRONT + mm(23.3), FRONT + mm(157.0)), mm(3.4), mm(1.35)

# (row, column of the grip's back, half width in mm)
GRIP = ((231.2, 214.5, 9.6), (234.5, 216, 10.4), (240, 224.5, 11.6), (247, 234, 12.7), (256, 243.5, 13.5), (267, 251.5, 13.9),
        (280, 257, 14.0), (295, 259, 14.0), (310, 257, 14.0), (327, 252, 14.0), (347, 245.5, 14.1), (370, 238.5, 14.2), (395, 233.6, 14.3),
        (422, 231, 14.3), (450, 230, 14.3), (470, 230.6, 14.3), (474.6, 233, 13.4))


def _outline(inset):
    """The lower's edge with its pressed corners drawn in by `inset`."""
    k = mm(inset)
    y, z = P(*REAR_TOP, HALF)
    ey, ez = P(*EAR, HALF)
    fall = (z - k - (ez - k)) / (y - ey)
    lower = [(*P(c, r, HALF), mm(q)) for c, r, q in EDGE]
    lower[-1] = (FRONT, FLOOR + k, mm(1.0))
    slant = (lower[0][1] - ez) / (lower[0][0] - ey)
    ear_y = ey + k / (fall - slant)  # keeps the ear's corner on the slanted edge
    ear = (ear_y, ez + slant * (ear_y - ey), mm(1.5))
    return [(REAR - k, z - k + fall * -k, mm(max(5.0 - inset, 0.5))), ear, *lower, (REAR - k, FLOOR + k, mm(max(6.0 - inset, 0.5)))]


def _lower(bm):
    layers = [(HALF - mm(BEND * (1 - math.cos(a))), BEND * (1 - math.sin(a))) for a in (math.pi / 2 * k / 3 for k in range(4))]
    flat = [p[:2] for p in _outline(0.0)]
    steps = mesh.fillet_steps(flat, 3)
    rings = []
    for x, inset in layers + [(-x, i) for x, i in reversed(layers)]:
        rings.append([(x, y, z) for y, z in mesh.fillet(_outline(inset), 0.0, 3, steps=steps)])
    mesh.loft(bm, rings)


def _lower_room(bm):
    """The inside, open on top in front of the rear cover."""
    x = HALF - SHEET
    y0, y1 = REAR - mm(2.2), FRONT + mm(1.8)
    top = P(*EAR, HALF)[1]
    # its rear corner follows the bend outside
    side = [(y0, FLOOR + SHEET, mm(4.4)), (y0, top - mm(4.6), 0), (Y(146, HALF), top - mm(1.8), 0), (Y(146, HALF), top + mm(9), 0), (y1, top + mm(9), 0), (y1, FLOOR + SHEET, 0)]
    mesh.prism(bm, mesh.fillet(side, 0.0, 4), -x, x)


def _lower_holes(bm):
    yf, yb, half = WELL_INNER
    k = mm(1.1)
    mesh.loft(bm, [plan(yf - k, yb + k, half + k, mm(6.5), mm(2.6), z) for z in (FLOOR - mm(4), FLOOR + SHEET + mm(1))])
    mesh.box(bm, (-mm(4.2), Y(470), FLOOR - mm(3)), (mm(4.2), Y(414), FLOOR + SHEET + mm(1)))
    for at, right, left in HOLES:
        across(bm, at, mm(right), -HALF + SHEET + mm(1), -HALF - mm(2), 20)
        across(bm, at, mm(left), HALF - SHEET - mm(1), HALF + mm(2), 20)
    for s in (1, -1):
        x0, x1 = sorted((s * mm(16.4), s * mm(21.0)))
        mesh.box(bm, (x0, REAR - mm(5), FLOOR + mm(2.2)), (x1, REAR + mm(3), FLOOR + mm(12.5)))
    # the way through for the barrel
    mesh.lathe(bm, [(-mm(4), mm(9.8)), (mm(6), mm(9.8))], (0, FRONT, BORE_Z), (0, 1, 0), 24)


def _housing(bm):
    foot = WELL_FOOT
    mesh.loft(bm, [plan(WELL_FRONT, WELL_BACK, WELL, mm(6.6), mm(2.2), z, 4) for z in (foot, FLOOR + mm(0.3))])


def _weld(bm):
    """The bead round the housing's top."""
    rings = [(FLOOR - mm(2.6), 0.0), (FLOOR - mm(2.0), 0.7), (FLOOR - mm(0.9), 1.25), (FLOOR + mm(0.5), 1.45)]
    mesh.loft(bm, [plan(WELL_FRONT - mm(k), WELL_BACK - mm(1), WELL + mm(k), mm(6.6 + k), mm(2.2), z, 4) for z, k in rings])


def _lump(bm):
    """Half round across, with a plain end at its top."""
    c0, c1, foot, top = LUMP
    y0, y1 = Y(c1, WELL), Y(c0, WELL)
    z0, z1 = Z(foot, LUMP_OUT), Z(top, LUMP_OUT)
    middle, half, base = (y0 + y1) / 2, (y1 - y0) / 2, WELL - mm(1.4)

    def ring(z):
        arc = [math.pi * k / 12 for k in range(13)]
        return [(-mm(12.2), y0, z), *[(-(base + (LUMP_OUT - base) * math.sin(a) ** 0.85), middle - half * math.cos(a), z) for a in arc],
                (-mm(12.2), y1, z)]
    mesh.loft(bm, [ring(z0), ring(z1)])


def _well(bm):
    yf, yb, half = WELL_INNER
    rings = [(WELL_FOOT - mm(1), 1.4), (WELL_FOOT + mm(1), 0.0), (FLOOR + mm(6), 0.0)]
    mesh.loft(bm, [plan(yf - mm(k), yb + mm(k), half + mm(k), mm(5.4), mm(1.6), z, 4) for z, k in rings])


def _guard(bm):
    line = mesh.fillet(pts(GUARD, GUARD_HALF), 0.0, 10, closed=False)
    n = len(line)
    ring = mesh.strip(line, GUARD_THICK)
    outer, inner = ring[:n], ring[n:][::-1]
    e = mm(0.5)

    def towards(a, b, k):
        d = math.dist(a, b)
        return tuple(p + (q - p) * k / d for p, q in zip(a, b))
    rows = []
    for a, b in zip(outer, inner):
        a1, b1 = towards(a, b, e), towards(b, a, e)
        h = GUARD_HALF
        rows.append([(h, *a1), (h, *b1), (h - e, *b), (e - h, *b), (-h, *b1), (-h, *a1), (e - h, *a), (h - e, *a)])
    mesh.loft(bm, rows)


def _upper_section(drop, foot, r, y):
    x, top = UPPER - drop, TOP - drop
    arc = [(x - r + r * math.cos(a), top - r + r * math.sin(a)) for a in (math.pi / 2 * k / 4 for k in range(5))]
    return [(px, y, z) for px, z in [(x, foot), *arc, *[(-a, z) for a, z in reversed(arc)], (-x, foot)]]


UPPER_REAR, UPPER_FRONT, UPPER_FOOT = REAR - mm(4.0), FRONT + mm(0.35), Z(151, HALF) - mm(4.0)


def _upper(bm):
    mesh.loft(bm, [_upper_section(d, UPPER_FOOT, mm(2.8), y) for y, d in ((UPPER_REAR, 0.0), (UPPER_FRONT + mm(0.5), 0.0), (UPPER_FRONT, mm(0.5)))])


def _rib(at):
    def build(bm):
        z = FLOOR + at
        rings = []
        for x, grow in ((UPPER - mm(0.8), 0.6), (UPPER, 0.5), (UPPER + RIB_OUT * 0.75, -0.7), (UPPER + RIB_OUT, -1.7)):
            r = RIB_HALF + mm(grow)
            y0, y1 = RIB_ENDS[0] + RIB_HALF, RIB_ENDS[1] - RIB_HALF
            ring = [(y1 + r * math.sin(a), z + r * math.cos(a)) for a in (math.pi * k / 8 for k in range(9))]
            ring += [(y0 - r * math.sin(a), z - r * math.cos(a)) for a in (math.pi * k / 8 for k in range(9))]
            rings.append([(x, y, q) for y, q in ring])
        mesh.loft(bm, rings)
    return build


def _upper_room(bm):
    mesh.loft(bm, [_upper_section(SHEET, UPPER_FOOT - mm(5), mm(1.4), y) for y in (UPPER_REAR + mm(5), UPPER_FRONT + mm(3.4))])


def _upper_holes(bm):
    mesh.prism(bm, mesh.fillet(pts(PORT, UPPER), 0.0, 4), -mm(30), -mm(12))
    w, y0, y1 = mm(4.4), frame.KNOB_Y - mm(4.4), frame.KNOB_Y + frame.BOLT_TRAVEL + mm(4.6)
    slot = [(w * math.cos(a), y1 - w + w * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))]
    slot += [(-x, y0 + y1 - y) for x, y in slot]
    mesh.loft(bm, [[(x, y, z) for x, y in slot] for z in (TOP - mm(6), TOP + mm(5))])
    # it stops short of the lower's front, and of the cover at the rear
    mesh.box(bm, (-mm(30), FRONT - mm(4), UPPER_FOOT - mm(3)), (mm(30), FRONT + mm(2.9), Z(151, HALF) - mm(0.9)))
    mesh.box(bm, (-mm(30), REAR - mm(15), TOP - mm(3.2)), (mm(30), REAR + mm(3), TOP + mm(4)))
    for s in (1, -1):
        across(bm, frame.SCREW, mm(3.1), s * (UPPER - SHEET - mm(1)), s * (UPPER + mm(3)), 18)
    mesh.lathe(bm, [(-mm(3), mm(9.8)), (mm(9), mm(9.8))], (0, UPPER_FRONT, BORE_Z), (0, 1, 0), 24)


def _grip_ring(row, col, half):
    """Flat sides, a soft edge set in from the back, and a back that is rounded across. It reaches a little
    into the housing except at its two ends."""
    into = -mm(0.15) if row in (GRIP[0][0], GRIP[-1][0]) else mm(1.2)
    z, back, front = Z(row, mm(8)), Y(col, mm(2)), WELL_BACK - into
    h, sag, r = mm(half), mm(2.4), mm(2.6)
    side = back - sag
    arc = [(h - r + r * math.cos(a), side - r + r * math.sin(a)) for a in (0.0, 0.42, 0.84, 1.22)]
    x0, y0 = arc[-1]
    crown = [(x0 * k, y0 + (back - y0) * (1 - k * k)) for k in (0.72, 0.40, 0.0)]
    left = [(h, front), (h, (front + arc[0][1]) / 2), *arc, *crown]
    return [(x, y, z) for x, y in left + [(-x, y) for x, y in reversed(left[:-1])]]


def _grip(bm):
    mesh.loft(bm, [_grip_ring(*station) for station in GRIP])


def _catch_room(bm):
    mesh.box(bm, (-mm(6.4), Y(259.6), WELL_FOOT - mm(3)), (mm(6.4), Y(214), Z(455)))


def _rear_sight(bm):
    """The tall flat plate, with its peep hole, standing out of the lower's rear corner."""
    y0, y1, half, top, r = REAR - mm(3.7), REAR - mm(1.3), mm(8.0), Z(33.4), mm(2.5)
    foot = Z(84)
    corner = [(half - r + r * math.cos(a), top - r + r * math.sin(a)) for a in (math.pi / 2 * k / 4 for k in range(5))]
    face = [(half, foot), *corner, *[(-x, z) for x, z in reversed(corner)], (-half, foot)]
    mesh.extrude_y(bm, face, y0, y1)


def _peep(bm):
    mesh.lathe(bm, [(-mm(6), mm(1.7)), (mm(6), mm(1.7))], (0, REAR - mm(2.5), frame.SIGHT_Z), (0, 1, 0), 16)


def _pins(bm):
    """The pins that show at both sides, each a little below the sheet."""
    # the pin's middle, radius on the right and left, and how deep its ends lie there
    for at, right, left, deep in ((frame.REAR_PIN, 2.45, 2.25, 0.9), (frame.TRIGGER, 2.6, 2.1, 0.35), (frame.TAKEDOWN, 4.7, 4.2, 0.1)):
        for s, r in ((-1, right), (1, left)):
            x0, x1 = s * mm(12), s * (HALF - mm(deep))
            across(bm, at, mm(r), x0, x1, 16, mm(0.35))
    for s in (1, -1):
        across(bm, frame.SCREW, mm(2.9), s * mm(12), s * (UPPER - mm(0.3)), 14, mm(0.35))


def _pin_marks(bm):
    """A hexagon socket in each screw and a turned centre in the takedown pin."""
    for s in (1, -1):
        across(bm, frame.SCREW, mm(1.5), s * (UPPER - mm(1.8)), s * (UPPER + mm(1)), 6)
        across(bm, frame.TAKEDOWN, mm(1.5), s * (HALF - mm(1.6)), s * (HALF + mm(1)), 12)


def build():
    made("Lower", _lower, shading.STEEL, 0.25, angle=45, segments=1, first=(_lower_room,), cut=_lower_holes)
    made("Housing", fuse(_housing, _weld, _lump, _guard), shading.STEEL, 0.3, angle=50, segments=1, cut=_well)
    made("Upper", fuse(_upper, *(_rib(z) for z in RIBS)), shading.STEEL, 0.25, angle=40, segments=1, first=(_upper_room,), cut=_upper_holes)
    made("Grip", _grip, shading.GRIP, 0.5, angle=50, segments=2, cut=_catch_room)
    made("RearSight", _rear_sight, shading.STEEL, 0.35, angle=50, segments=1, cut=_peep)
    made("Pins", _pins, shading.PINS, 0.2, angle=179, sharp=35, segments=1, cut=_pin_marks)
