"""The SIG SG 550 family's 30-round magazine: smoked clear plastic with the rounds showing through
it, studs on its right side and hooks on its left that couple magazines side by side."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round556

mm = mesh.mm_

COLLECTION = "Mag_SG550"
# the origin is the back edge where it leaves the well; it is straight above that and curves
# towards the muzzle below
TILT, RADIUS = math.radians(3.7), mm(546.0)
TOP, FOOT = -mm(31.0), mm(142.5)
DEPTH = 67.0
# half the section, back to front: (half width, distance from the back edge)
SECTION = [(7.6, 0.0), (9.7, 0.9), (9.9, 6.4), (11.2, 7.6), (11.4, 45.4), (12.4, 46.0), (12.4, 47.6), (11.5, 48.4), (11.5, 49.6), (12.4, 50.4),
           (12.4, 52.0), (11.2, 52.8), (10.8, 63.4), (8.8, 66.3), (6.5, DEPTH)]
STATIONS = (TOP, 0.0, mm(30), mm(60), mm(90), mm(118), FOOT)
RIB_END = mm(121.0)

ROUNDS = 30
COLUMN_X, HEAD_IN = mm(4.15), mm(6.4)
STEP = math.sqrt((round556.DIAMETER + mm(0.1)) ** 2 - (2 * COLUMN_X) ** 2)
FIRST = TOP - mm(4.4)
CASE = ((0.0, 4.80), (1.1, 4.80), (1.6, 4.25), (2.6, 4.75), (36.0, 4.60), (39.0, 3.15), (44.7, 3.15))
BULLET = ((44.6, 2.85), (50.0, 2.30), (55.0, 1.00), (57.4, 0.0))
LAST = FIRST + STEP * (ROUNDS - 1)
STUDS = ((mm(21.0), mm(29.5)), (mm(75.0), mm(26.5)))
ALPHA = 0.80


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


def _ring(s, section, grow=0.0):
    middle = mm(DEPTH) / 2
    half = []
    for x, d in section:
        d = mm(d)
        p = at(s, d + grow * max(-1.0, min(1.0, (d - middle) / middle * 1.6)))
        half.append((mm(x) + grow, p.x, p.y))
    return half + [(-x, y, z) for x, y, z in reversed(half)]


def _body(bm):
    plain = [(min(x, 11.3) if 45 < d < 53 else x, d) for x, d in SECTION]
    foot = [(x + (0.9 if 7 < d < 64 else 0.6), d) for x, d in plain]
    rings = [_ring(s, SECTION) for s in STATIONS if s < RIB_END]
    rings += [_ring(RIB_END - mm(1), SECTION), _ring(RIB_END, plain), _ring(FOOT, plain), _ring(FOOT + mm(0.6), foot, mm(0.5)),
              _ring(FOOT + mm(8.0), foot, mm(0.5)), _ring(FOOT + mm(9.0), foot, -mm(0.5))]
    mesh.loft(bm, rings)
    for s, d in STUDS:
        p = at(s, d)
        mesh.lathe(bm, [(-mm(1), mm(3.6)), (mm(0.7), mm(3.4)), (mm(0.9), mm(2.5)), (mm(2.3), mm(2.5)), (mm(2.5), mm(3.1)), (mm(3.3), mm(3.1)),
                        (mm(3.6), mm(2.7)), (mm(3.6), mm(1.6)), (mm(1.2), mm(1.5)), (mm(1.2), 0)], (-mm(11.3), p.x, p.y), (-1, 0, 0), 12)
    # the upper hook opens upwards and the lower one down and forward, so a second magazine turns on
    for (s, d), opens in zip(STUDS, ((0, 0, 1), (0, -0.85, -0.5))):
        p = at(s, d)
        a = mesh.axis_angle((1, 0, 0), opens)
        mesh.lathe_arc(bm, [(-mm(1.0), mm(3.4)), (-mm(1.0), mm(5.6)), (mm(3.2), mm(5.4)), (mm(3.6), mm(5.0)), (mm(3.6), mm(3.0)), (mm(2.6), mm(2.7))],
                       (mm(11.3), p.x, p.y), (1, 0, 0), a + math.radians(75), a + math.radians(285), 8)


def _slab_across(bm, s0, s1, d0, d1, half):
    rings = []
    for s in (s0, s1):
        a, b = at(s, d0), at(s, d1)
        rings.append([(half, *a), (half, *b), (-half, *b), (-half, *a)])
    mesh.loft(bm, rings)


def _fittings(bm):
    """The feed lips, and the follower and its spring pressed down by a full load."""
    for side in (1, -1):
        lip = [at(TOP + mm(1), mm(7)), at(TOP - mm(7.0), mm(7)), at(TOP - mm(7.0), mm(33)), at(TOP + mm(1), mm(44))]
        mesh.slab(bm, [(p.x, p.y, mm(1.0)) for p in lip], *sorted((side * mm(8.8), side * mm(10.1))), mm(0.6), steps=1)
    top = LAST + round556.DIAMETER / 2 + mm(0.8)
    _slab_across(bm, top, top + mm(6), mm(8), mm(62), mm(9.4))
    wire, s, k = [], top + mm(6), 0
    while s < FOOT - mm(3):
        p = at(s, mm(12) if k % 4 in (0, 3) else mm(45))
        wire.append((mm(7.6) * (1 if k % 4 in (0, 1) else -1), p.x, p.y))
        s += mm(1.6)
        k += 1
    mesh.sweep(bm, wire, mm(0.75), 4)


def _rounds(bm):
    for k in range(ROUNDS):
        side = 1 if k % 2 == 0 else -1
        p, down, ahead = back(FIRST + STEP * k)
        q = p + ahead * HEAD_IN
        forward, base = (0, ahead.x, ahead.y), (side * COLUMN_X, q.x, q.y)
        if k < 2:
            round556.build(bm, base, forward, (0, -down.x, -down.y), 0, 1, sides=10, arc=(-125.0, 125.0) if k == 0 else None)
        else:
            round556.build(bm, base, forward, (side, 0, 0), 0, 1, sides=4, arc=(-92.0, 92.0), case=CASE, bullet=BULLET)


def pocket(bm, location, above, below, grow=mm(0.7)):
    """Cutter for a well, from `above` the origin to `below` it."""
    x, y, z = location
    plain = [(9.9, 0.0), (9.9, 6.0), (12.5, 6.8), (12.5, 63.0), (8.8, DEPTH)]
    mesh.loft(bm, [[(a + x, b + y, c + z) for a, b, c in _ring(s, plain, grow)] for s in (-above, 0.0, below)])


def translucent(body):
    """Give the body its own copy of the set's material, seen through."""
    clear = body.data.materials[0].copy()
    clear.name = body.data.materials[0].name + "_Clear"
    bsdf = next(n for n in clear.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Alpha"].default_value = ALPHA
    clear.surface_render_method = "BLENDED"
    body.data.materials[0] = clear
    return clear


def place(collection, origin, clear_mat, black_mat, brass_mat, copper_mat, prefix="SG550MAG"):
    body = finish(part(prefix + "_Mag30", collection, _body, clear_mat), mm(0.3), segments=1, angle=50.0)
    finish(part(prefix + "_Fittings", collection, _fittings, black_mat, parent=body), mm(0.25), segments=1, angle=179.0)
    part(prefix + "_Rounds", collection, _rounds, [brass_mat, copper_mat], parent=body)
    body.location = origin
    return body
