import math

import bmesh

from weapon_kit import mesh
from weapon_kit.maker import TURNED

from . import frame
from .frame import P, mm

AXIS_Y = (0, 1, 0)


def crop(x, y):
    """A point read off the 3.2 times enlargement of the picture's middle, as (y, z)."""
    return P(440 + x / 3.2, y / 3.2)


def outline(points):
    return [(*crop(x, y), mm(r)) for x, y, r in points]


def turned(bm, profile, segs=40, x=0.0, z=None, closed=False):
    """(y, radius) points turned about an axis along the gun, the bore's unless given."""
    y0 = profile[0][0]
    mesh.lathe(bm, [(y - y0, r) for y, r in profile], (x, y0, frame.BORE_Z if z is None else z),
               AXIS_Y, segs, closed=closed)


def crease(ob, angle=32.0):
    """Marks a turned part's steps sharp, in place of a bevel."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(math.pi) < math.radians(angle)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def lathe_part(make, name, build, material, origin=(0.0, 0.0, 0.0), **kw):
    return crease(make(name, build, material, 0.2, origin, TURNED, segments=1, **kw))


def across(bm, y, z, r, x0, x1, segs=16):
    mesh.cylinder(bm, (x0, y, z), (x1, y, z), r, segs)


def screw(bm, side, surface, y, z, r=mm(3.0), proud=mm(1.2), segs=10):
    """A slotted head: two half discs, the slot open to the surface under them."""
    base, top, slot = surface - mm(0.6), surface + proud, r * 0.16
    a0 = math.asin(slot / r)
    for sign in (1, -1):
        arc = [(r * math.cos(a), r * math.sin(a) * sign)
               for a in (a0 + (math.pi - 2 * a0) * k / (segs // 2) for k in range(segs // 2 + 1))]
        x0, x1 = sorted((side * base, side * top))
        mesh.prism(bm, [(y + u, z + v) for u, v in arc], x0, x1)


def joined(bm):
    """A cutter that touches nothing: the cut still welds a part's overlapping shapes into one."""
    mesh.box(bm, (mm(200), 0, 0), (mm(201), mm(1), mm(1)))


def plate(bm, pts, x0, x1, r=0.4):
    mesh.slab(bm, pts, x0, x1, mm(r), steps=1)
