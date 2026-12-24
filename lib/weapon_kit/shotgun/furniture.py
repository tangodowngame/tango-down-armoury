import bisect
import math

from .. import mesh
from ..mesh import mm_ as mm


def at(table, x, k=1):
    """Column k of a table sorted by its first column, read at x."""
    xs = [p[0] for p in table]
    i = max(1, min(len(table) - 1, bisect.bisect_left(xs, x)))
    a, b = table[i - 1], table[i]
    return a[k] + (b[k] - a[k]) * min(1.0, max(0.0, (x - a[0]) / (b[0] - a[0])))


def butt(bm, stations, corner=5):
    """A shoulder stock lofted along the gun: stations are (y, floor z, comb z, half width, toe
    radius, comb radius) from the front, and may end with a rake: how far y grows for each metre
    below the comb."""
    rings = []
    for y, z0, z1, half, toe, comb, *rake in stations:
        ring = mesh.rounded_rect(y, half, z0, z1, toe, comb, corner)
        if rake:
            ring = [(x, y + rake[0] * (z1 - z), z) for x, y, z in ring]
        rings.append(ring)
    mesh.loft(bm, rings)


def wrap_groove(bm, y0, y1, half, floor, corner, depth, top, stop=None, out=mm(34)):
    """Cutter for a groove round a forend of half width `half` with round lower corners, from
    `top` down. It runs right under the belly, or stops on each side `stop` degrees into the
    corner."""
    h, low, r = half - depth, floor + depth, corner - depth
    turn = 90.0 if stop is None else stop
    arc = [(h - r + r * math.cos(a), low + r + r * math.sin(a))
           for a in (-math.radians(turn) * k / 5 for k in range(6))]
    if stop is None:
        inner = [(h, top)] + arc + [(-x, z) for x, z in reversed(arc)] + [(-h, top)]
        mesh.extrude_y(bm, inner + [(-out, top), (-out, low - mm(9)), (out, low - mm(9)),
                                    (out, top)], y0, y1)
        return
    a, far = -math.radians(stop), r + mm(12)
    end = (h - r + far * math.cos(a), low + r + far * math.sin(a))
    side = [(h, top)] + arc + [end, (out, end[1]), (out, top)]
    mesh.extrude_y(bm, side, y0, y1)
    mesh.extrude_y(bm, [(-x, z) for x, z in reversed(side)], y0, y1)


def grip_ribs(bm, lines, x_in, width=mm(2.0), x_out=mm(30)):
    """Cutters for ribs across a grip's two sides: `lines` are ((y, z), (y, z)) and the cut goes
    in to x_in, so the rib fades out where the grip curves away."""
    for a, b in lines:
        strip = mesh.strip([a, b], width)
        mesh.prism(bm, strip, x_in, x_out)
        mesh.prism(bm, strip, -x_out, -x_in)
