"""A pistol grip lofted between a front and a back strap read off a side picture."""
import math

from . import mesh


def ring(front, back, half, square=2.6, egg=0.12, count=20):
    """A rounded section between two (y, z) points, a little narrower at the front."""
    (y0, z0), (y1, z1) = front, back
    pts = []
    for k in range(count):
        a = 2 * math.pi * k / count
        c, s = math.cos(a), math.sin(a)
        u = 0.5 * (1 - math.copysign(abs(c) ** (2 / square), c))
        x = math.copysign(abs(s) ** (2 / square), s) * half * (1 - egg + 2 * egg * u)
        pts.append((x, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u))
    return pts


def grip(bm, stations, **shape):
    """stations: (front, back, half width) from the housing to the heel."""
    mesh.loft(bm, [ring(*s, **shape) for s in stations])
