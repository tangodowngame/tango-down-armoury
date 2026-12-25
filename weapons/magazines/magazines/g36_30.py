"""The G36's 30-round magazine: smoked clear plastic with the rounds showing through it, a
black floor plate, and the studs and hooks that couple two magazines side by side."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round556

mm = mesh.mm_

COLLECTION = "Mag_G36"
# the origin is the back edge where it leaves the well; it is straight above that and curves
# towards the muzzle below
TILT, RADIUS = math.radians(3.4), mm(345.0)
TOP, FOOT = -mm(58.0), mm(113.0)
DEPTH = 68.5
# half the section, back to front: (half width, distance from the back edge)
SECTION = [(6.4, 0.0), (8.2, 0.8), (8.4, 5.0), (11.2, 6.2), (11.4, 42.6), (12.3, 43.2), (12.3, 46.4),
           (11.0, 47.2), (10.6, 65.0), (8.6, 68.0), (6.5, DEPTH)]
STATIONS = (TOP, -mm(30), 0.0, mm(16), mm(32), mm(48), mm(64), mm(80), mm(96), FOOT)

ROUNDS = 30
COLUMN_X, HEAD_IN = mm(4.4), mm(5.2)
STEP = math.sqrt((round556.DIAMETER + mm(0.1)) ** 2 - (2 * COLUMN_X) ** 2)
FIRST = TOP - mm(4.4)
CASE = ((0.0, 4.80), (1.1, 4.80), (1.6, 4.25), (2.6, 4.75), (36.0, 4.60), (39.0, 3.15), (44.7, 3.15))
BULLET = ((44.6, 2.85), (50.0, 2.30), (55.0, 1.00), (57.4, 0.0))
LAST = FIRST + STEP * (ROUNDS - 1)
STUDS = ((mm(15), mm(32)), (mm(93), mm(32)))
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
        k = (d - middle) / middle
        p = at(s, d + grow * max(-1.0, min(1.0, k * 1.6)))
        half.append((mm(x) + grow, p.x, p.y))
    return half + [(-x, y, z) for x, y, z in reversed(half)]


def _body(bm):
    mesh.loft(bm, [_ring(s, SECTION) for s in STATIONS])


def _slab_across(bm, s0, s1, d0, d1, half, r):
    """A block across the magazine between two stations, its edges rounded."""
    def ring(s, inset):
        a, b = at(s, d0 + inset), at(s, d1 - inset)
        h = half - inset
        c = mm(2.5)
        out = []
        for x, d in ((h - c, 0), (h, c), (h, -c), (h - c, -0.0)):
            p = a if d >= 0 and len(out) < 2 else b
            q = p + back(s)[2] * d
            out.append((x, q.x, q.y))
        return out + [(-x, y, z) for x, y, z in reversed(out)]
    e = r * 0.3
    mesh.loft(bm, [ring(s0, r), ring(s0 + e, e), ring(s0 + r, 0.0), ring(s1 - r, 0.0),
                   ring(s1 - e, e), ring(s1, r)])


def _fittings(bm):
    _slab_across(bm, FOOT - mm(1.5), FOOT + mm(9.0), -mm(2.6), mm(DEPTH + 2.4), mm(13.8), mm(1.4))
    for side in (1, -1):
        lip = [at(TOP + mm(0.5), mm(9)), at(TOP - mm(7.0), mm(9)), at(TOP - mm(7.0), mm(33)),
               at(TOP + mm(0.5), mm(44))]
        mesh.slab(bm, [(p.x, p.y, mm(1.0)) for p in lip],
                  *sorted((side * mm(8.6), side * mm(10.6))), mm(0.6), steps=1)
    top = LAST + round556.DIAMETER / 2 + mm(0.8)
    _slab_across(bm, top, top + mm(5), mm(8), mm(63), mm(9.0), mm(0.8))
    _slab_across(bm, top + mm(4.5), FOOT - mm(3), mm(48.5), mm(62.5), mm(8.4), mm(0.8))
    wire, s, k = [], top + mm(5.5), 0
    while s < FOOT - mm(4):
        x = mm(7.0) * (1 if k % 4 in (0, 1) else -1)
        p = at(s, mm(12) if k % 4 in (0, 3) else mm(45))
        wire.append((x, p.x, p.y))
        s += mm(0.95)
        k += 1
    mesh.sweep(bm, wire, mm(0.75), 4)
    for s, d in STUDS:
        p = at(s, d)
        x = mm(11.4)
        mesh.lathe(bm, [(-mm(1.5), 0), (-mm(1.5), mm(2.0)), (mm(1.4), mm(2.0)), (mm(1.6), mm(3.6)),
                        (mm(2.6), mm(3.6)), (mm(3.0), mm(3.0)), (mm(3.0), 0)], (x, p.x, p.y),
                   (1, 0, 0), 16)
        mesh.lathe_arc(bm, [(-mm(1.0), mm(2.9)), (-mm(1.0), mm(4.9)), (mm(2.6), mm(4.9)),
                            (mm(2.6), mm(2.9))], (-x, p.x, p.y), (-1, 0, 0),
                       *_open_upwards(), 10)


def _open_upwards():
    up = mesh.axis_angle((-1, 0, 0), (0, 0, 1))
    return up + math.radians(62), up + math.radians(298)


def _rounds(bm):
    for k in range(ROUNDS):
        side = 1 if k % 2 == 0 else -1
        s = FIRST + STEP * k
        p, down, ahead = back(s)
        q = p + ahead * HEAD_IN
        forward = (0, ahead.x, ahead.y)
        base = (side * COLUMN_X, q.x, q.y)
        if k < 2:
            round556.build(bm, base, forward, (0, -down.x, -down.y), 0, 1, sides=8,
                           arc=(-125.0, 125.0) if k == 0 else None)
        else:
            round556.build(bm, base, forward, (side, 0, 0), 0, 1, sides=4, arc=(-92.0, 92.0),
                           case=CASE, bullet=BULLET)


def pocket(bm, location, above, below, grow=mm(0.7)):
    """Cutter for a well, from `above` the origin to `below` it."""
    x, y, z = location
    plain = [(8.4, 0.0), (8.4, 5.4), (12.4, 6.0), (12.4, 64.0), (8.8, DEPTH)]
    stations = [-above] + [s for s in STATIONS if 0 <= s < below] + [below]
    mesh.loft(bm, [[(a + x, b + y, c + z) for a, b, c in _ring(s, plain, grow)]
                   for s in stations])


def translucent(body):
    """Give the body its own copy of the set's material, seen through."""
    clear = body.data.materials[0].copy()
    clear.name = body.data.materials[0].name + "_Clear"
    bsdf = next(n for n in clear.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Alpha"].default_value = ALPHA
    clear.surface_render_method = "BLENDED"
    body.data.materials[0] = clear
    return clear


def place(collection, origin, clear_mat, black_mat, brass_mat, copper_mat, prefix="G36MAG"):
    body = finish(part(prefix + "_Mag30", collection, _body, clear_mat), mm(0.3), segments=1,
                  angle=50.0)
    finish(part(prefix + "_Fittings", collection, _fittings, black_mat, parent=body), mm(0.25),
           segments=1, angle=179.0)
    part(prefix + "_Rounds", collection, _rounds, [brass_mat, copper_mat], parent=body)
    body.location = origin
    return body
