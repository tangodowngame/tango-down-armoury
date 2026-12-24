"""The accessory rail (MIL-STD-1913) and the clamp that rides on one."""
import math

import bmesh

from . import mesh
from .mesh import mm_ as mm

HALF, TOP_HALF = mm(10.6), mm(7.8)
PITCH, SLOT, DEPTH = mm(10.0), mm(5.2), mm(3.0)
EDGE = mm(3.6)  # below the top, where the sides turn in towards the neck


def rail(bm, y0, y1, base, plain=(0.0, 0.0), ends=(0.0, 0.0)):
    """A slotted rail along Y with its top at z = 0 and its foot at `base` (negative). `plain`
    is the length left unslotted at each end, `ends` how far each end's top corner is cut
    down."""
    neck = -EDGE - (HALF - TOP_HALF)
    before = set(bm.verts)

    def ring(y, top, slot=False):
        x, z = TOP_HALF, -DEPTH if slot else -min(top, DEPTH - mm(0.1))
        side = [(TOP_HALF, base), (TOP_HALF, neck), (HALF, -EDGE), (HALF, -DEPTH), (x, z)]
        return [(a, y, b) for a, b in side] + [(-a, y, b) for a, b in reversed(side)]
    first, last = y0 + max(plain[0], ends[0]), y1 - max(plain[1], ends[1])
    rings = [ring(y0, ends[0])] + ([ring(y0 + ends[0], 0.0)] if ends[0] else [])
    n = max(0, math.floor((last - first - SLOT) / PITCH + 1e-6) + 1)
    start = first + (last - first - SLOT - PITCH * (n - 1)) / 2
    for i in range(n):
        a = start + PITCH * i
        b = a + SLOT
        rings += [ring(a, 0.0), ring(a, 0.0, True), ring(b, 0.0, True), ring(b, 0.0)]
    rings += ([ring(y1 - ends[1], 0.0)] if ends[1] else []) + [ring(y1, ends[1])]
    mesh.loft(bm, rings)
    new = [v for v in bm.verts if v not in before]
    bmesh.ops.remove_doubles(bm, verts=new, dist=mm(0.01))


def saddle(bm, y0, y1, rail_top, top, half=HALF):
    """A clamp over the rail between y0 and y1, flat at `top`: jaws under the rail's edges, a
    bolt and its knob."""
    under = rail_top - mm(5.0)
    for side in (1, -1):
        x0, x1 = sorted((side * (half + mm(0.3)), side * (half + mm(3.4))))
        jaw = [(y0, under, mm(1.0)), (y1, under, mm(1.0)), (y1, top, mm(1.0)),
               (y0, top, mm(1.0))]
        mesh.slab(bm, jaw, x0, x1, mm(0.8), steps=1, segs=1)
    mesh.box(bm, (-half - mm(1.5), y0 + mm(0.6), rail_top + mm(0.2)),
             (half + mm(1.5), y1 - mm(0.6), top - mm(0.05)))
    y, z = (y0 + y1) / 2, rail_top - mm(1.2)
    mesh.lathe(bm, [(0, 0), (0, mm(5.6)), (mm(4.6), mm(5.6)), (mm(5.4), mm(4.8)), (mm(5.4), 0)],
               (-half - mm(3.2), y, z), (-1, 0, 0), 12)
    mesh.lathe(bm, [(0, 0), (0, mm(3.6)), (mm(1.6), mm(3.6)), (mm(2.2), mm(3.0)), (mm(2.2), 0)],
               (half + mm(3.2), y, z), (1, 0, 0), 12)
