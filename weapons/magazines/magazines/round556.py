import math

from mathutils import Vector

from weapon_kit import mesh

mm = mesh.mm_

CASE = ((0.0, 4.80), (0.8, 4.80), (1.2, 4.20), (2.0, 4.20), (2.6, 4.78), (36.0, 4.60),
        (39.0, 3.10), (44.7, 3.10))
BULLET = ((44.6, 2.85), (50.0, 2.30), (55.0, 1.00), (57.4, 0.0))
LENGTH = mm(57.4)
DIAMETER = mm(9.6)


def _span(profile, start, end):
    def at(d):
        for (s0, r0), (s1, r1) in zip(profile, profile[1:]):
            if s0 <= d <= s1:
                return (d, r0 + (r1 - r0) * (d - s0) / (s1 - s0))
        return None
    lo, hi = max(start, profile[0][0]), min(end, profile[-1][0])
    if lo >= hi:
        return []
    return [at(lo)] + [p for p in profile if lo < p[0] < hi] + [at(hi)]


def build(bm, base, forward, up, brass, copper, sides=6, arc=None, start=0.0, end=None,
          case=CASE, bullet=BULLET):
    if end is None:
        end = bullet[-1][0]
    base, f = Vector(base), Vector(forward).normalized()
    u = Vector(up)
    u = (u - f * f.dot(u)).normalized()
    s = f.cross(u)
    if arc is None:
        angles = [2 * math.pi * i / sides for i in range(sides)]
    else:
        a0, a1 = (math.radians(a) for a in arc)
        angles = [a0 + (a1 - a0) * i / sides for i in range(sides + 1)]
    n = len(angles)
    spans = n if arc is None else n - 1

    def ring(d, r):
        c = base + f * mm(d)
        if r <= 0.0:
            return [bm.verts.new(c)]
        return [bm.verts.new(c + (u * math.cos(a) + s * math.sin(a)) * mm(r)) for a in angles]
    for profile, index in ((_span(case, start, end), brass),
                           (_span(bullet, start, end), copper)):
        if len(profile) < 2:
            continue
        with mesh.material(index):
            rings = [ring(d, r) for d, r in profile]
            for r0, r1 in zip(rings, rings[1:]):
                for i in range(spans):
                    j = (i + 1) % n
                    if len(r1) == 1:
                        mesh._face(bm, (r0[i], r0[j], r1[0]))
                    else:
                        mesh._face(bm, (r0[i], r0[j], r1[j], r1[i]))
