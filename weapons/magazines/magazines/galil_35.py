"""The Galil's 35-round steel magazine: 5.56, curved, with pressed ribs down each side."""
import math

from mathutils import Matrix, Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round556

mm = mesh.mm_

COLLECTION = "Mag_Galil35"
# the origin is the back edge where it leaves the well; it is straight above that and curves
# towards the muzzle below
RADIUS = mm(418.0)
TOP, FOOT = -mm(20.5), mm(189.6)
DEPTH = 62.2
# half the section, back to front: (half width, distance from the back edge)
SECTION = [(7.4, 0.0), (9.2, 0.7), (9.8, 2.2), (9.8, 3.6), (11.0, 4.6), (11.0, 11.0), (11.9, 12.0), (11.9, 15.0), (11.0, 16.0), (11.0, 26.4), (11.9, 27.4),
           (11.9, 30.4), (11.0, 31.4), (11.0, 43.2), (11.9, 44.2), (11.9, 46.6), (11.1, 47.4), (11.1, 48.6), (11.7, 49.4), (11.7, 50.6), (10.3, 51.8),
           (10.3, 59.4), (9.2, 61.2), (6.6, DEPTH)]
PLAIN = 11.0  # above the well's mouth the ribs die away
STATIONS = (TOP, -mm(8), 0.0, mm(24), mm(48), mm(72), mm(96), mm(120), mm(144), mm(166), FOOT - mm(3.6))
LIP_OUT, LIP_IN, LIP = mm(8.6), mm(3.4), mm(5.2)
ROUNDS = 35
_R = round556.DIAMETER / 2
HEAD_IN = mm(2.6)
LIPS_TOP = -TOP + LIP
FIRST = (mm(2.2), LIPS_TOP - mm(0.5) - _R)
_NEXT_X = -mm(10.2) + _R
NEXT = (_NEXT_X, FIRST[1] - math.sqrt(round556.DIAMETER ** 2 - (FIRST[0] - _NEXT_X) ** 2))


def back(s):
    """The back edge at s below the origin, and the ways down and towards the muzzle there."""
    a = max(0.0, s) / RADIUS
    down, ahead = Vector((-math.sin(a), -math.cos(a))), Vector((-math.cos(a), math.sin(a)))
    if s <= 0:
        return down * s, down, ahead
    return Vector((-RADIUS, 0.0)) - ahead * RADIUS, down, ahead


def at(s, d):
    p, _, ahead = back(s)
    return p + ahead * d


def _ring(s, grow=0.0, plain=False):
    middle, side = mm(DEPTH) / 2, []
    for x, d in SECTION:
        x = mm(min(x, PLAIN) if plain else x) + grow
        d = mm(d)
        side.append((x, *at(s, d + grow * (1 if d > middle else -1))))
    return side + [(-x, y, z) for x, y, z in reversed(side)]


def _plate(s, grow, inset=0.0):
    x, d0, d1, r = mm(11.9) + grow - inset, -grow + inset, mm(DEPTH) + grow - inset, mm(3)
    pts = [(x, d0 + r), (x, d1 - r), (x - r * 0.3, d1 - r * 0.3), (x - r, d1), (r - x, d1), (r * 0.3 - x, d1 - r * 0.3), (-x, d1 - r), (-x, d0 + r),
           (r * 0.3 - x, d0 + r * 0.3), (r - x, d0), (x - r, d0), (x - r * 0.3, d0 + r * 0.3)]
    return [(a, *at(s, d)) for a, d in pts]


def _body(bm):
    mesh.loft(bm, [_ring(s, plain=s < -mm(10)) for s in STATIONS])
    e = mm(0.6)
    mesh.loft(bm, [_plate(FOOT - mm(4.2), mm(0.9), e), _plate(FOOT - mm(3.6), mm(0.9)), _plate(FOOT - e, mm(0.9)), _plate(FOOT, mm(0.9), e)])
    top = -TOP
    lips = [(-mm(2.0), top - mm(1), 0), (-mm(2.0), top + LIP, mm(1.5)), (-mm(38), top + LIP, mm(3)), (-mm(45), top - mm(1), 0)]
    for side in (1, -1):
        x0, x1 = sorted((side * LIP_IN, side * LIP_OUT))
        mesh.slab(bm, lips, x0, x1, mm(1.2), steps=2)
    # the lug at the front that hooks into the well, and the one at the back the catch holds
    mesh.slab(bm, [(-mm(DEPTH - 1), mm(12), 0), (-mm(DEPTH + 1.6), mm(11), mm(0.8)), (-mm(DEPTH + 1.6), -mm(11.6), mm(0.8)), (-mm(DEPTH - 1), -mm(13), 0)],
              -mm(4.6), mm(4.6), mm(0.6), steps=1)
    mesh.slab(bm, [(-mm(1), mm(1), 0), (mm(3.0), mm(0.4), mm(0.6)), (mm(3.0), -mm(5.4), mm(0.6)), (-mm(1), -mm(9), 0)], -mm(4.2), mm(4.2), mm(0.5), steps=1)


def _rounds(bm):
    for (x, z), arc, sides in ((FIRST, (-125.0, 125.0), 10), (NEXT, (-60.0, 60.0), 5)):
        round556.build(bm, (x, -HEAD_IN, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides, arc=arc)


def place(collection, origin, body_mat, brass_mat, copper_mat, prefix="GALILMAG"):
    """The origin is the back edge where it leaves the well."""
    def placed(build):
        def b(bm):
            with mesh.transformed(bm, Matrix.Translation(origin)):
                build(bm)
        return b

    body = part(prefix + "_Mag35", collection, placed(_body), body_mat, origin=tuple(origin))
    finish(body, mm(0.1), angle=179, segments=1)
    body.modifiers.remove(body.modifiers["Bevel"])
    body.data.set_sharp_from_angle(angle=math.radians(34.0))
    part(prefix + "_Rounds", collection, placed(_rounds), [brass_mat, copper_mat], origin=tuple(origin), parent=body)
    return body
