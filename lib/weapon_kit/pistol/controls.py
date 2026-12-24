"""Hammers, screws, buttons and levers."""
import math

from .. import mesh
from ..mesh import mm_ as mm


def both(x0, x1):
    """The spans (lo, hi) of a part that stands from x0 to x1 on each side."""
    return ((x0, x1), (-x1, -x0))


def side_slab(bm, outline, side, x0, x1, r, steps=2, segs=2):
    """A plate of (y, z, radius) points on one side of the gun, x0 and x1 measured outwards."""
    lo, hi = sorted((side * x0, side * x1))
    mesh.slab(bm, outline, lo, hi, r, steps=steps, segs=segs)


def across(bm, at, r, x0, x1, segs=16, edge=mm(0.4)):
    """A pin across the gun with its ends chamfered."""
    y, z = at
    mesh.lathe(bm, [(0.0, r - edge), (edge, r), (x1 - x0 - edge, r), (x1 - x0, r - edge)],
               (x0, y, z), (1, 0, 0), segs)


def dome(bm, at, side, x0, x1, r, rise=mm(0.8), segs=16):
    """A pin's rounded head, standing from x0 out to x1."""
    y, z = at
    d = x1 - x0
    mesh.lathe(bm, [(0.0, r), (d - rise, r), (d - rise * 0.45, r * 0.86), (d, r * 0.45), (d, 0.0)],
               (side * x0, y, z), (side, 0, 0), segs)


def slotted_screw(bm, at, side, x0, x1, r, slot=20.0, width=mm(0.9), segs=9):
    """A flat head in two halves, its slot at `slot` degrees and open to whatever it stands on."""
    y, z = at
    turn, a0 = math.radians(slot), math.asin(width / 2 / r)
    lo, hi = sorted((side * x0, side * x1))
    for half in (0.0, math.pi):
        arc = [turn + half + a0 + (math.pi - 2 * a0) * k / segs for k in range(segs + 1)]
        mesh.prism(bm, [(y + r * math.cos(a), z + r * math.sin(a)) for a in arc], lo, hi)


def ring(centre, r, a0, a1, steps):
    """Points of an arc in the side view, from a0 to a1 degrees."""
    y, z = centre
    return [(y + r * math.cos(math.radians(a0 + (a1 - a0) * k / steps)),
             z + r * math.sin(math.radians(a0 + (a1 - a0) * k / steps))) for k in range(steps + 1)]


def loop(bm, centre, r, wire, half, a0=0.0, a1=360.0, segs=20):
    """A flat ring standing in the side view, for a lanyard: `wire` is its width."""
    y, z = centre
    c = min(half, wire / 2) * 0.35
    section = [(-half, r - wire + c), (-half + c, r - wire), (half - c, r - wire),
               (half, r - wire + c), (half, r - c), (half - c, r), (-half + c, r), (-half, r - c)]
    mesh.lathe(bm, section, (0.0, y, z), (1, 0, 0), segs, closed=True)
