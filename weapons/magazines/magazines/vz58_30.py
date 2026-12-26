"""The Sa vz. 58's own 30-round magazine: 7.62x39, light alloy, deeper than an AK's, with long ribs
and grooves pressed down each side."""
import math

from mathutils import Matrix, Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round556
from .round_ak import R762

mm = mesh.mm_

COLLECTION = "Mag_VZ58"
# the origin is the back edge where it leaves the well; above that it is straight, below it curves
# towards the muzzle
TILT, RADIUS = math.radians(5.64), mm(247.6)
TOP = -mm(16.5)
DEPTH = 66.8
FOOT = mm(219.4)
CUT = 8.6
HALF, WELL_HALF = 13.0, 11.4
# the side from back to front: distance from the back edge, half width, and its half width above the
# ribs' round tops
SIDE = [(12.6, 13.0, 13.0), (14.6, 11.6, 11.6), (16.6, 11.6, 11.6), (17.8, 12.1, 12.1), (22.0, 12.1, 12.1), (24.6, 13.0, 12.1), (26.0, 13.0, 12.1), (28.0, 11.6, 12.1),
        (31.0, 11.6, 12.1), (33.6, 13.0, 12.1), (35.2, 13.0, 12.1), (37.2, 11.8, 12.1), (40.6, 11.8, 12.1), (42.4, 11.0, 11.0), (48.0, 11.0, 11.0), (50.8, 13.0, 13.0),
        (54.0, 13.0, 13.0), (56.0, 11.6, 11.6), (59.2, 11.6, 11.6), (61.4, 13.0, 13.0)]
# the step out below the well is level when the magazine is in the rifle
SHOULDER, SLANT = (mm(8.2), mm(9.4)), 0.137
RIB_TOP = (mm(12.4), mm(14.4))
GROOVE_FOOT = (mm(207.8), mm(210.6))
LIP_OUT, LIP_IN, LIP = mm(9.6), mm(4.6), mm(4.6)
ROUNDS = 30
_R = mm(R762["diameter"]) / 2
HEAD_IN = mm(4.2)
FIRST = (mm(2.4), -TOP + LIP - mm(0.6) - _R)
_NEXT_X = -mm(10.6) + _R
NEXT = (_NEXT_X, FIRST[1] - math.sqrt((2 * _R) ** 2 - (FIRST[0] - _NEXT_X) ** 2))


def back(s):
    """The back edge at s below the origin, and the ways down and towards the muzzle there."""
    a = TILT + max(0.0, s) / RADIUS
    down, ahead = Vector((-math.sin(a), -math.cos(a))), Vector((-math.cos(a), math.sin(a)))
    if s <= 0:
        return down * s, down, ahead
    centre = Vector((-math.cos(TILT), math.sin(TILT))) * RADIUS
    return centre - ahead * RADIUS, down, ahead


def at(s, d):
    p, _, ahead = back(s)
    return p + ahead * d


def _side(half, press, ribs, start=0.0):
    """Half the section from back to front: (half width, distance from the back edge)."""
    line = [(half - 4.2, start), (half - 1.5, start + 0.9), (half - 0.3, start + 2.4), (half, start + 4.2)]
    line += [(half + ((above + (rib - above) * ribs) - HALF) * press, max(d, start + 4.3 + d * 0.01)) for d, rib, above in SIDE]
    return line + [(half, DEPTH - 3.6), (half - 0.4, DEPTH - 1.9), (half - 1.7, DEPTH - 0.6), (half - 4.0, DEPTH)]


def _ring(s, half, press, ribs, start=0.0, slant=0.0):
    side = []
    for x, d in _side(half, press, ribs):
        side.append((mm(x), *at(s + slant * mm(d), mm(d))))
    return side + [(-x, y, z) for x, y, z in reversed(side)]


def _plate(s, inset):
    a, b, x = 13.0 + inset, 59.0 - inset, HALF + 1.2 - inset
    r = 2.6
    pts = [(x, a + 1), (x, b - r), (x - r * 0.3, b - r * 0.3), (x - r, b), (r - x, b), (r * 0.3 - x, b - r * 0.3), (-x, b - r), (-x, a + 1), (1 - x, a), (x - 1, a)]
    return [(mm(p), *at(s, mm(d))) for p, d in pts]


def _body(bm):
    k = SLANT
    rings = [_ring(TOP, WELL_HALF, 0, 0, slant=math.tan(TILT)), _ring(TOP + mm(3), WELL_HALF, 0, 0, slant=math.tan(TILT)), _ring(SHOULDER[0], WELL_HALF, 0, 0, slant=k), _ring(SHOULDER[1], HALF, 1, 0, slant=k),
             _ring(RIB_TOP[0], HALF, 1, 0, slant=k), _ring(RIB_TOP[1], HALF, 1, 1, slant=k)]
    n = 12
    s0, s1 = RIB_TOP[1], GROOVE_FOOT[0]
    rings += [_ring(s0 + (s1 - s0) * i / n, HALF, 1, 1, slant=k * max(0.0, 1 - i / 4)) for i in range(1, n)]
    # the back corner is cut away near the floor, so the last rings start further from the back edge
    rings += [_ring(GROOVE_FOOT[0], HALF, 1, 1, 0.2), _ring(GROOVE_FOOT[1], HALF, 0, 0, CUT * 0.25), _ring(FOOT, HALF, 0, 0, CUT)]
    mesh.loft(bm, rings)
    e = mm(0.5)
    mesh.loft(bm, [_plate(FOOT - mm(1.4), 0.5), _plate(FOOT - mm(1.4) + e, 0.0), _plate(FOOT + mm(1.7) - e, 0.0), _plate(FOOT + mm(1.7), 0.5)])
    top = -TOP
    lips = [(-mm(3.0), top - mm(1.6), 0), (-mm(3.0), top + LIP, mm(1.5)), (-mm(40), top + LIP, mm(3)), (-mm(50), top - mm(1.6), 0)]
    for side in (1, -1):
        x0, x1 = sorted((side * LIP_IN, side * LIP_OUT))
        mesh.slab(bm, lips, x0, x1, mm(1.2), steps=2)
    # the lugs that hook over the front of the well and that the catch holds behind it
    f, b = at(-mm(6), mm(DEPTH)), at(-mm(12.4), 0.0)
    mesh.slab(bm, [(f.x + mm(2), f.y + mm(5), 0), (f.x - mm(1.9), f.y + mm(3.6), mm(0.6)), (f.x - mm(1.9), f.y - mm(1.6), mm(0.6)), (f.x + mm(2), f.y - mm(3), 0)],
              -mm(5.0), mm(5.0), mm(0.6), steps=1)
    mesh.slab(bm, [(b.x - mm(2), b.y + mm(2.4), 0), (b.x + mm(1.3), b.y + mm(1.8), mm(0.4)), (b.x + mm(1.3), b.y - mm(1.9), mm(0.4)), (b.x - mm(2), b.y - mm(1.9), 0)],
              -mm(4.0), mm(4.0), mm(0.5), steps=1)


def _rounds(bm):
    for (x, z), arc, sides in ((FIRST, (-125.0, 125.0), 12), (NEXT, (-60.0, 60.0), 6)):
        round556.build(bm, (x, -HEAD_IN, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides, arc=arc, case=R762["case"], bullet=R762["bullet"])


def place(collection, origin, body_mat, case_mat, bullet_mat, prefix="VZ58MAG"):
    """The origin is the back edge where it leaves the well."""
    def placed(build):
        def b(bm):
            with mesh.transformed(bm, Matrix.Translation(origin)):
                build(bm)
        return b

    body = part(prefix + "_Mag30", collection, placed(_body), body_mat, origin=tuple(origin))
    finish(body, mm(0.1), angle=179, segments=1)
    body.modifiers.remove(body.modifiers["Bevel"])
    body.data.set_sharp_from_angle(angle=math.radians(30.0))
    part(prefix + "_Rounds", collection, placed(_rounds), [case_mat, bullet_mat], origin=tuple(origin), parent=body)
    return body
