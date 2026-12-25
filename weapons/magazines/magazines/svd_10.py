"""The SVD's ten-round magazine, traced from a right side picture of the rifle.

Origin: the rear edge of the body where it meets the receiver's underside, on the middle plane;
the front looks along -Y. Its width is judged from what two staggered rims need.
"""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part, world
from weapon_kit.settle import settle

from . import round762r

mm = mesh.mm_

COLLECTION = "Mag_SVD10"
SCALE = 0.61388  # mm per pixel of the picture
CORNER = (685.4, 231.4)
HALF = mm(13.4)
WALL = mm(1.0)

BODY = [(690.5, 193.5, 1.5), (822.5, 193.5, 1.5), (824.5, 214, 1), (821.8, 233, 40), (817.6, 273, 60),
        (818.6, 311, 60), (822.6, 340, 1), (690.6, 370, 1), (685.6, 319, 60), (683.4, 276, 60),
        (685.4, 237, 20), (687.5, 214, 6)]
PLATE = [(690.8, 368.4, 0.8), (825.4, 338.6, 0.8), (826.2, 343.2, 1.2), (703, 374.4, 1.5), (692, 373.4, 1.2)]
LIPS = [(692.3, 197, 0), (692.3, 184, 2.5), (796, 184, 5), (803, 197, 0)]
# (column, row) down the middle of each pressed rib, and its width in mm
RIBS = (([(722, 241), (722.4, 276), (723.5, 327)], 3.8), ([(745.8, 240), (745.8, 276), (746.8, 321)], 3.8),
        ([(774.9, 235), (773.6, 276), (774.8, 316)], 4.8), ([(799, 236), (797.8, 276), (798.6, 311.5)], 3.8),
        ([(711, 237.4), (766, 235.6)], 3.4), ([(709.5, 277.4), (764, 276.4)], 3.6),
        ([(783, 236.4), (799, 236.0)], 3.4), ([(781.4, 276.2), (813, 275.4)], 3.6),
        ([(697.4, 341), (814.6, 316)], 3.6), ([(698, 352), (816, 327.6)], 3.6))
RIB_PROUD = mm(2.0)
SPINE = [(692.5, 238, 2), (699, 238, 2), (698, 276, 40), (700, 330, 1.5), (695, 331, 1.5), (691.5, 319, 30),
         (690, 276, 40)]

_R = round762r.RIM / 2
ROUND_BASE = 694.2
TOP = (mm(2.6), -mm((195.0 - CORNER[1]) * SCALE))
_NEXT_X = -(HALF - WALL - _R)
NEXT = (_NEXT_X, TOP[1] - math.sqrt(round762r.RIM ** 2 - (TOP[0] - _NEXT_X) ** 2))


def at(col, row):
    return -mm((col - CORNER[0]) * SCALE), -mm((row - CORNER[1]) * SCALE)


def _pts(points):
    return [(*at(c, r), mm(k)) for c, r, k in points]


def _body(bm):
    mesh.slab(bm, _pts(BODY), -HALF, HALF, mm(1.8), steps=2, segs=3)
    mesh.slab(bm, _pts(PLATE), -HALF - mm(1.3), HALF + mm(1.3), mm(0.8), steps=1)
    for side in (1, -1):
        def slab(points, x0, x1, r):
            mesh.slab(bm, points, *sorted((side * x0, side * x1)), r, steps=1)
        slab(_pts(LIPS), mm(7.2), HALF - mm(0.3), mm(1.2))
        for line, width in RIBS:
            _rib(bm, side, line, mm(width))
        slab(_pts(SPINE), HALF - mm(1.0), HALF + mm(1.1), mm(0.9))


def _rib(bm, side, line, width):
    """A half-round pressing along a line, sinking into the wall at both ends."""
    path = [at(*p) for p in line]
    if len(path) > 2:
        path = mesh.fillet([(*p, mm(90)) for p in path], 0.0, segs=3, closed=False)
    path = [Vector(p) for p in path]
    first, last = (path[0] - path[1]).normalized(), (path[-1] - path[-2]).normalized()
    stations = [(path[0] + first * width * 0.42, 0.55, 0.3), *((p, 1.0, 1.0) for p in path),
                (path[-1] + last * width * 0.42, 0.55, 0.3)]
    rings = []
    for i, (p, wide, high) in enumerate(stations):
        a, b = stations[max(i - 1, 0)][0], stations[min(i + 1, len(stations) - 1)][0]
        across = Vector((-(b - a).y, (b - a).x)).normalized() * width * wide
        ring = []
        for u, h in ((-0.5, -0.6), (-0.27, 0.95), (0.27, 0.95), (0.5, -0.6)):
            q = p + across * u
            ring.append((side * (HALF + RIB_PROUD * (h * high if h > 0 else h)), q.x, q.y))
        rings.append(ring)
    mesh.loft(bm, rings)


def _hollow(bm):
    """Opens the top so that the rounds stand in it."""
    y0, z = at(820.9, 186)
    y1, _ = at(690.5 + WALL / mm(SCALE), 186)
    mesh.box(bm, (-HALF + WALL, y0, at(0, 224)[1]), (HALF - WALL, y1, z))


def _rounds(bm):
    y = at(ROUND_BASE, 0)[0]
    for x, z in (TOP, NEXT):
        round762r.build(bm, (x, y, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=12)
        for f in bm.faces:
            f.smooth = True
    # what is under them is dark
    a, b = at(696.4, 0)[0], at(817.5, 0)[0]
    with mesh.material(2):
        low, high = at(0, 223)[1], at(0, 214)[1]
        mesh.box(bm, (-HALF + WALL + mm(0.3), b, low), (HALF - WALL - mm(0.3), a, high))


def _caps(build):
    """Closes the rounds' bases, which show from behind."""
    import bmesh

    def b(bm):
        build(bm)
        edges = [e for e in bm.edges if e.is_boundary]
        bmesh.ops.holes_fill(bm, edges=edges, sides=20)
    return b


def place(collection, origin, body_mat, brass_mat, copper_mat, prefix="SVDMAG"):
    body = part(prefix + "_Mag10", collection, _body, body_mat)
    finish(body, mm(0.3), segments=1, angle=86, cut=_hollow)
    settle(body, mm(0.08))
    rounds = part(prefix + "_Rounds", collection, _caps(_rounds), [brass_mat, copper_mat, body_mat], parent=body)
    here = world(body)
    body.location = tuple(body.location[i] + origin[i] - here[i] for i in range(3))
    return body
