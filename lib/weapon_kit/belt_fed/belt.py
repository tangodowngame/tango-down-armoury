"""A belt of linked rounds laid along a path across the gun."""
from collections import namedtuple

from mathutils import Vector

from .. import mesh
from ..mesh import mm_ as mm

Station = namedtuple("Station", "x z along out")
# `own` and `next` are the bands, (start, end) in mm from the case head, that a link wraps round its
# own round and round the next one; `strap` joins them. A one-piece belt leaves `next` empty.
Link = namedtuple("Link", "pitch radius thick own next strap")
M27 = Link(pitch=mm(11.7), radius=mm(4.9), thick=mm(0.94), own=((8.0, 14.6), (31.0, 36.0)),
           next=((16.4, 29.4),), strap=(9.7, 34.3))
M13 = Link(pitch=mm(14.9), radius=mm(5.92), thick=mm(0.9), own=((8.0, 14.4), (33.0, 39.0)),
           next=((16.6, 31.0),), strap=(9.7, 37.4))


def stations(path, pitch, count, start=0.0):
    """`count` places a pitch apart along the path, the first `start` along it. `out` points to the
    side of the belt that is up in the feedway."""
    pts = [Vector(p) for p in path]
    runs = [(b - a).length for a, b in zip(pts, pts[1:])]
    if start + pitch * (count - 1) > sum(runs):
        raise ValueError("the path is too short for %d rounds" % count)

    def at(s):
        for i, run in enumerate(runs):
            if s <= run or i == len(runs) - 1:
                return pts[i].lerp(pts[i + 1], s / run)
            s -= run
    out = []
    for k in range(count):
        s = start + pitch * k
        along = (at(min(sum(runs), s + pitch / 2)) - at(max(0.0, s - pitch / 2))).normalized()
        p = at(s)
        out.append(Station(p.x, p.y, along, Vector((-along.y, along.x))))
    return out


def _loop(bm, at, y, band, link, segs):
    d0, d1 = mm(band[0]), mm(band[1])
    r, o = link.radius, link.radius + link.thick
    mesh.lathe(bm, [(d0, r), (d0, o), (d1, o), (d1, r)], (at.x, y, at.z), (0, -1, 0), segs)


def _strap(bm, a, b, y, link):
    """The strip in the valley between two rounds."""
    c = Vector((a.x + b.x, a.z + b.z)) / 2
    along = Vector((b.x - a.x, b.z - a.z)).normalized()
    out = Vector((-along.y, along.x))
    lift, half = link.radius * 0.5, link.pitch * 0.2
    ring = [c + along * u * half + out * (lift + v * link.thick / 2)
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mesh.loft(bm, [[(p.x, y - mm(d), p.y) for p in ring] for d in link.strap])


def build(bm, places, head_y, make_round, link, link_slot, segs=8):
    """`make_round(bm, base, forward, up)` lays one round; its case head stands at y = head_y(k).
    The links go in material slot `link_slot`, and the last one holds only its own round."""
    for k, at in enumerate(places):
        make_round(bm, (at.x, head_y(k), at.z), (0, -1, 0), (at.out.x, 0, at.out.y))
    with mesh.material(link_slot):
        for k, at in enumerate(places):
            y = head_y(k)
            for band in link.own:
                _loop(bm, at, y, band, link, segs)
            if k:
                for band in link.next:
                    _loop(bm, at, y, band, link, segs)
                _strap(bm, places[k - 1], at, y, link)
