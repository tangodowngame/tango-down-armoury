"""Shapes the G36's parts share."""
import math

from weapon_kit import mesh
from weapon_kit.mesh import mm_ as mm


def both(bm, build):
    """build(bm, side) on the left (1) and the right (-1)."""
    for side in (1, -1):
        build(bm, side)


def side_slab(bm, side, points, x0, x1, r, steps=2):
    mesh.slab(bm, points, *sorted((side * x0, side * x1)), r, steps=steps)


def ring(y_at, half):
    """A closed section from its left half, (x, z) from the bottom to the top; y_at gives the
    station's y for a height, so an end can slope."""
    return [(x, y_at(z), z) for x, z in half] + [(-x, y_at(z), z) for x, z in reversed(half)]


def between(line, z):
    """Straight-line reading of [(z, y), ...], z falling or rising."""
    line = sorted(line)
    if z <= line[0][0]:
        return line[0][1]
    for (z0, y0), (z1, y1) in zip(line, line[1:]):
        if z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    return line[-1][1]


def screw(bm, side, x, at, r=mm(4.9)):
    """A pan-head screw; screw_cross cuts its slot."""
    mesh.lathe(bm, [(-mm(2), 0), (-mm(2), r), (mm(1.4), r), (mm(2.3), r * 0.72), (mm(2.3), 0)],
               (side * x, *at), (side, 0, 0), 14)


def screw_cross(bm, side, x, at, r=mm(4.9)):
    y, z = at
    a, b = r * 0.52, r * 0.13
    x0, x1 = sorted((side * (x + mm(1.25)), side * (x + mm(4))))
    cross = [(a, b), (b, b), (b, a), (-b, a), (-b, b), (-a, b), (-a, -b), (-b, -b), (-b, -a),
             (b, -a), (b, -b), (a, -b)]
    c = math.sqrt(0.5)
    mesh.prism(bm, [(y + (p - q) * c, z + (p + q) * c) for p, q in cross], x0, x1)


def window(bm, points, half, r, past=mm(2)):
    """Cutter for a hole right through a part `half` thick each side, both mouths rounded by r."""
    flat = [p[:2] for p in points]
    steps = [3 if p[2] else 0 for p in points]
    rings = []
    for x, out in ((half + past, r), (half, r), (half - r * 0.3, r * 0.3), (half - r, 0.0)):
        moved = mesh.offset(flat, -out) if out else flat
        line = mesh.fillet([(y, z, p[2] + out if p[2] else 0.0)
                            for (y, z), p in zip(moved, points)], 0.0, steps=steps)
        rings.append((x, line))
    rings += [(-x, line) for x, line in reversed(rings)]
    mesh.loft(bm, [[(x, y, z) for y, z in line] for x, line in rings])


def tube(bm, y0, y1, z, r, r_in, lip=mm(0.8), segs=24):
    """A turned sleeve from y0, inside the gun, to its rounded lip at y1."""
    n = abs(y1 - y0)
    mesh.lathe(bm, [(0, r_in), (0, r), (n - lip, r), (n - lip * 0.35, r - lip * 0.35),
                    (n, r - lip), (n, r_in)],
               (0, y0, z), (0, 1 if y1 > y0 else -1, 0), segs, closed=True)


def ringed_pin(bm, side, x, at, r, hole):
    """A pin's hollow head standing 1.6 mm off a side face."""
    e = mm(0.6)
    mesh.lathe(bm, [(-mm(2), r), (mm(1.6) - e, r), (mm(1.6), r - e), (mm(1.6), hole),
                    (-mm(1.8), hole)], (side * x, *at), (side, 0, 0), 12)


def disc(bm, y, z, r, segs=24, x=0.0, bulge=mm(0.8), side=1, depth=mm(1.5)):
    """A lens facing the muzzle (side -1) or the rear (1)."""
    mesh.lathe(bm, [(-depth, 0), (-depth, r), (0, r), (bulge * 0.7, r * 0.55), (bulge, 0)],
               (x, y, z), (0, side, 0), segs)
