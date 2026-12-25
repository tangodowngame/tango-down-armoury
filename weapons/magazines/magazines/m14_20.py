"""The M14's 20-round steel box magazine: 7.62 mm NATO, straight, and set so that it leans forward."""
import math

from mathutils import Matrix, Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round762

mm = mesh.mm_

COLLECTION = "Mag_M14_20"
# the origin is the back edge where it leaves the well; the box leans LEAN degrees towards the muzzle
LEAN = 4.95
TOP, FOOT_BACK, FOOT_FRONT = -mm(39.0), mm(91.2), mm(89.4)
DEPTH, HALF = 74.9, 12.2
# half the section, back to front: (half width, distance from the back edge)
SECTION = [(9.8, 0.0), (11.6, 0.6), (HALF, 1.8), (HALF, 6.0), (10.9, 6.9), (10.9, 9.0), (HALF, 9.9), (HALF, 47.8), (10.8, 48.9), (10.8, 52.4),
           (HALF, 53.5), (HALF, 70.3), (11.5, 72.6), (9.8, 74.2), (7.4, DEPTH)]
LIP_OUT, LIP_IN, LIP = mm(10.6), mm(5.0), mm(10.4)
_R = round762.DIAMETER / 2
_down = Vector((-math.sin(math.radians(LEAN)), -math.cos(math.radians(LEAN))))
_ahead = Vector((-math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))))
LIPS_TOP = -TOP + LIP
FIRST = (mm(2.4), LIPS_TOP - mm(0.6) - _R)
_NEXT_X = -mm(HALF - 0.9) + _R
NEXT = (_NEXT_X, FIRST[1] - math.sqrt(round762.DIAMETER ** 2 - (FIRST[0] - _NEXT_X) ** 2))


def at(s, d):
    """(y, z) at s below the origin and d in front of the back edge."""
    return tuple(_down * s + _ahead * d)


def _ring(s, grow=0.0, plain=False, tilt=0.0):
    middle, side = mm(DEPTH) / 2, []
    for x, d in SECTION:
        if plain and 6.0 < d < 70:
            x = HALF
        d = mm(d)
        side.append((mm(x) + grow, *at(s + tilt * d / mm(DEPTH), d + grow * (1 if d > middle else -1))))
    return side + [(-x, y, z) for x, y, z in reversed(side)]


def outline(gap):
    """(y, z) corners of the box in the well, `gap` larger all round, from below its mouth to its lips."""
    return [at(mm(30), -gap), at(mm(30), mm(DEPTH) + gap), at(TOP - LIP - mm(1), mm(DEPTH) + gap), at(TOP - LIP - mm(1), -gap)]


def _body(bm):
    slope = FOOT_FRONT - FOOT_BACK
    mesh.loft(bm, [_ring(s, plain=s < -mm(9), tilt=slope if s > mm(40) else 0.0)
                   for s in (TOP, -mm(9.5), -mm(7), FOOT_BACK - mm(3.0), FOOT_BACK - mm(1.7))])
    # the floor plate's rim and the tongue that locks it
    mesh.loft(bm, [_ring(FOOT_BACK - s, g, True, slope) for s, g in ((mm(2.0), -mm(0.4)), (mm(1.4), mm(0.4)), (mm(0.4), mm(0.4)), (0.0, 0.0))])
    a, b = mm(21.5), mm(50.0)
    foot = [FOOT_BACK + slope * d / mm(DEPTH) for d in (a, b)]
    mesh.slab(bm, [(*at(foot[0] - mm(0.3), a), 0), (*at(foot[0] + mm(1.15), a), 0), (*at(foot[1] + mm(1.15), b), 0), (*at(foot[1] - mm(0.3), b), 0)],
              -mm(8), mm(8), 0.0)
    lips = [(*at(TOP + mm(1), mm(2)), 0), (*at(TOP - LIP, mm(2)), mm(1.5)), (*at(TOP - LIP, mm(41)), mm(4)), (*at(TOP + mm(1), mm(50)), 0)]
    for side in (1, -1):
        x0, x1 = sorted((side * LIP_IN, side * LIP_OUT))
        mesh.slab(bm, lips, x0, x1, mm(1.4), steps=2)


def _rounds(bm):
    # they lie level with the bore, not square to the box
    head = at(TOP - LIP / 2, mm(1.6))[0]
    for (x, z), arc, sides in ((FIRST, (-130.0, 130.0), 12), (NEXT, (-60.0, 60.0), 6)):
        round762.build(bm, (x, head, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=sides, arc=arc)


def place(collection, origin, body_mat, brass_mat, copper_mat, prefix="M14MAG"):
    """The origin is the back edge where it leaves the well."""
    def placed(build):
        def b(bm):
            with mesh.transformed(bm, Matrix.Translation(origin)):
                build(bm)
        return b

    body = part(prefix + "_Mag20", collection, placed(_body), body_mat, origin=tuple(origin))
    finish(body, mm(0.1), angle=179, segments=1)
    body.modifiers.remove(body.modifiers["Bevel"])
    body.data.set_sharp_from_angle(angle=math.radians(34.0))
    part(prefix + "_Rounds", collection, placed(_rounds), [brass_mat, copper_mat], origin=tuple(origin), parent=body)
    return body
