"""A belt that does not come apart: open-backed steel pockets, each joined to the next by a spiral
of wire that lies between two rounds."""
from collections import namedtuple

from mathutils import Vector

from .. import mesh
from ..mesh import mm_ as mm

# `bands` are (start, end, inner radius) in mm from the case head, `back` the half width of the
# strip behind the round, `coil` the spiral's (start, end, radius, turns)
Pocket = namedtuple("Pocket", "pitch bands thick back coil")
PK = Pocket(pitch=mm(22.6), bands=((16.5, 21.5, 6.15), (45.0, 51.0, 4.45)), thick=mm(1.1), back=mm(3.6),
            coil=(22.5, 44.5, 2.3, 5))


def _bands(bm, at, y, pocket, segs):
    for d0, d1, r in pocket.bands:
        r, o = mm(r), mm(r) + pocket.thick
        mesh.lathe(bm, [(mm(d0), r), (mm(d0), o), (mm(d1), o), (mm(d1), r)], (at.x, y, at.z), (0, -1, 0), segs,
                   closed=True)


def _plate(bm, corners, d0, d1, y):
    mesh.loft(bm, [[(p.x, y - mm(d), p.y) for p in corners] for d in (d0, d1)])


def _back(bm, at, y, pocket, out):
    """The strip that joins a pocket's bands behind the round."""
    along, c = Vector(at.along), Vector((at.x, at.z))
    w, t = pocket.back, pocket.thick
    (d0, _, r0), (_, d1, r1) = pocket.bands[0], pocket.bands[-1]
    rings = []
    for d, r in ((d0 + 1.3, r0), (36.0, r0), (43.0, r1 + 0.5), (d1 - 1.3, r1)):
        n = c - out * mm(r - 0.25)
        ring = (n - along * w, n + along * w, n + along * w - out * t, n - along * w - out * t)
        rings.append([(p.x, y - mm(d), p.y) for p in ring])
    mesh.loft(bm, rings)


def _joint(bm, a, b, y, pocket, side):
    """The wings of two pockets and the spiral that hinges them."""
    pa, pb = Vector((a.x, a.z)), Vector((b.x, b.z))
    along = (pb - pa).normalized()
    out = Vector((-along.y, along.x)) * side
    d0, d1, r, turns = pocket.coil
    reach = (pb - pa).length / 2
    mid = (pa + pb) / 2 - out * mm(1.6)
    for s in (-1, 1):
        near, far = mid + along * s * mm(r * 0.7), mid + along * s * (reach - mm(5.4))
        t = out * pocket.thick / 2
        _plate(bm, (near - t, far - t, far + t, near + t), d0 + 0.8, d1 - 0.8, y)
    line, step = [(mm(d0), mm(r * 0.62))], (d1 - d0) / turns
    for k in range(turns):
        line += [(mm(d0 + step * (k + 0.5)), mm(r))]
        line += [(mm(d0 + step * (k + 1)), mm(r * 0.62))]
    mesh.lathe(bm, line, (mid.x, y, mid.y), (0, -1, 0), 5)


def build(bm, places, head_y, make_round, pocket, slot, side=1, segs=10):
    """`places` come from `belt.stations`; `side` is 1 for a path that leaves to the left and -1 to
    the right. `make_round(bm, base, forward, up)` lays one round, its case head at y = head_y(k)."""
    for k, at in enumerate(places):
        out = Vector(at.out) * side
        make_round(bm, (at.x, head_y(k), at.z), (0, -1, 0), (out.x, 0, out.y))
        with mesh.material(slot):
            _bands(bm, at, head_y(k), pocket, segs)
            _back(bm, at, head_y(k), pocket, out)
            if k:
                _joint(bm, places[k - 1], at, head_y(k), pocket, side)
