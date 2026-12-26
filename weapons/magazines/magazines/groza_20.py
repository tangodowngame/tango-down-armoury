"""The OTs-14 Groza's 20-round 9x39 magazine: a slightly curved pressed steel box with a row of eight raised
pads up each side and a narrower front.

Its outline and pads are read from the rifle's right side picture. Its width is worked out from two staggered
columns of rounds, and the part inside the rifle is judged.

Origin: the back edge where it leaves the well, on the middle plane. Its front is towards -Y."""
import math

from mathutils import Matrix, Vector

from weapon_kit import markings, mesh, wear
from weapon_kit.maker import Maker
from weapon_kit.shapes import crease

from . import round939

mm = mesh.mm_

SET, PREFIX, COLLECTION = "GrozaMag20", "GROZAMAG", "Mag_Groza20"
FINISH = "GrozaEnamel"
TILT, RADIUS = math.radians(5.4), 980.0  # the back edge's lean where it leaves the well, and its bend
DEPTH, HALF, WALL = 64.2, 13.5, 1.2
TOP, FOOT = -30.0, 147.4  # mm down the back edge
LIPS_IN = 5.4
# half the section, back to front: (half width, distance from the back edge)
SECTION = ((8.6, 0.0), (11.2, 0.8), (12.2, 2.4), (12.3, 5.0), (HALF, 6.2), (HALF, 43.4), (12.2, 44.8), (12.2, 59.6), (11.0, 62.6), (8.0, DEPTH))
PLAIN = ((8.6, 0.0), (11.2, 0.8), (12.6, 2.4), (12.9, 5.0), (12.9, 6.2), (12.9, 43.4), (12.9, 44.8), (12.9, 59.6), (11.4, 62.6), (8.0, DEPTH))
# pads: distance down the back edge to the first, their pitch, and how far their middle is from the edge
FIRST, PITCH, PAD_AT = 18.4, 15.8, 27.8
PAD_FOOT, PAD_TOP = (13.2, 4.7), (11.3, 3.2)  # half length and half height at the wall and on top
PAD_OUT = HALF + 1.45
LAST = (FIRST + 7 * PITCH + 0.6, 1.9)  # the bottom pad is deeper by this much each way
ROUND_AT = (3.2, TOP + 4.9)


def at(s, d):
    """(y, z) of the point s mm down the back edge from the well and d mm ahead of it."""
    a = TILT + max(0.0, s) / RADIUS
    down, ahead = Vector((-math.sin(a), -math.cos(a))), Vector((-math.cos(a), math.sin(a)))
    if s <= 0:
        return (down * s + ahead * d) * mm(1)
    first = Vector((-math.cos(TILT), math.sin(TILT)))
    return ((first - ahead) * RADIUS + ahead * d) * mm(1)


def _ring(s, grow=0.0, section=SECTION):
    side = [(mm(x + grow), *at(s, d + grow * (d - DEPTH / 2) / (DEPTH / 2))) for x, d in section]
    return side + [(-x, y, z) for x, y, z in reversed(side)]


def _stadium(half, high, ends=4):
    """(along, down) round a pad's outline."""
    out = []
    for side in (1, -1):
        for k in range(ends + 1):
            a = math.radians(-90 + 180 * k / ends)
            out.append((side * (half - high + high * math.cos(a)), side * high * math.sin(a)))
    return out


def _pad(bm, side, s, taller):
    rings = []
    for x, (half, high) in ((HALF - 1.0, PAD_FOOT), (HALF + 0.1, PAD_FOOT), (PAD_OUT - 0.25, (PAD_TOP[0] + 0.5, PAD_TOP[1] + 0.5)), (PAD_OUT, PAD_TOP)):
        rings.append([(side * mm(x), *at(s + v, PAD_AT + u)) for u, v in _stadium(half, high + taller)])
    mesh.loft(bm, rings)


def _body(bm):
    down = [_ring(s, 0.0, PLAIN) for s in (TOP, 0.4)] + [_ring(s) for s in (1.4, 30.0, 60.0, 90.0, 120.0, FOOT - 3.6)]
    mesh.loft(bm, down)
    # the floor plate, folded round the foot
    mesh.loft(bm, [_ring(s, g, PLAIN) for s, g in ((FOOT - 4.4, 0.2), (FOOT - 3.0, 0.75), (FOOT - 0.5, 0.75), (FOOT, 0.1))])
    y, z = at(FOOT - 1.0, 36.0)
    down = Vector((0.0, *(at(FOOT, 36.0) - at(FOOT - 1.0, 36.0))))
    mesh.lathe(bm, [(0.0, mm(4.6)), (mm(2.4), mm(4.6)), (mm(3.0), mm(3.8))], (0.0, y, z), down, 14)
    for side in (1, -1):
        for k in range(7):
            _pad(bm, side, FIRST + PITCH * k, 0.0)
        _pad(bm, side, *LAST)
    lips = [(*at(TOP + 1.0, 1.6), 0.0), (*at(TOP - 3.4, 1.6), mm(1.6)), (*at(TOP - 3.4, 30.0), mm(5)), (*at(TOP + 1.0, 42.0), 0.0)]
    for side in (1, -1):
        mesh.slab(bm, lips, *sorted((side * mm(LIPS_IN), side * mm(12.2))), mm(1.6), steps=2)


def _hollow(bm):
    """Opens the top so that the rounds stand in it."""
    corners = [at(s, d) for s, d in ((TOP - 8, 2.2), (TOP - 8, DEPTH - 1.6), (-9, DEPTH - 1.6), (-9, 2.2))]
    mesh.prism(bm, [tuple(p) for p in corners], -mm(LIPS_IN), mm(LIPS_IN))
    mesh.loft(bm, [_ring(s, -WALL, PLAIN) for s in (TOP - 1.2, -9.0)])


def _rounds(bm):
    d, s = ROUND_AT
    ahead = Vector((0.0, *(at(s, 1) - at(s, 0))))
    r = round939.RIM / 2
    x = mm(2.6)
    beside = -(mm(12.9 - WALL) - r - mm(0.1))
    drop = math.sqrt((2 * r) ** 2 - (x - beside) ** 2) / mm(1)
    for px, below, sides in ((x, 0.0, 14), (beside, drop, 12)):
        round939.build(bm, (px, *at(s + below, d)), ahead, (0, 0, 1), 0, 1, sides=sides)


def paint(g, co, m, col, rough, w):
    """Black enamel, thin at the edges and scuffed through on the pads, more at the top of the row."""
    p = markings.xyz(g, co)
    m["rub"] = wear.edges(g, co, m, mm(0.6), 0.55)
    top = g.ramp(g.math("ABSOLUTE", p["X"]), mm(PAD_OUT - 0.5), mm(PAD_OUT - 0.15))
    specks = g.ramp(g.noise(co, 1500.0, detail=4.0, rough=0.65), 0.36, 0.60)
    patches = g.ramp(g.noise(co, 95.0, detail=3.0), 0.30, 0.62)
    share = g.math("ADD", 0.36, g.math("MULTIPLY", g.ramp(p["Z"], -mm(125), -mm(20)), 0.62))
    bare = g.math("MULTIPLY", g.math("MULTIPLY", top, g.math("ADD", g.math("MULTIPLY", specks, 0.55), g.math("MULTIPLY", patches, 0.45))), share)
    return col, rough, g.math("MAXIMUM", g.math("MULTIPLY", m["rub"], 0.7), bare), None


def place(matrix, material, collection=COLLECTION, prefix=PREFIX):
    """Made at the scene's origin and then moved, so the saved UVs fit it on every gun."""
    made = Maker(prefix, collection)
    body = made("Mag20", _body, material(FINISH), 0.2, angle=179, sharp=34, segments=1, cut=_hollow, merge=mm(0.05))
    crease(made("Rounds", _rounds, [material("SteelCase"), material("Copper")], 0.05, angle=179, segments=1, parent=body), 40)
    body.location = Matrix(matrix).to_translation()
    return body
