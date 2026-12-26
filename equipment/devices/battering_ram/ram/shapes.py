"""Turned parts, weld beads and bent bars, on the objective bomb's Shape."""
import math

from mathutils import Vector

from bomb.shapes import Shape, frame

# local x to the left, y up, z forward along the tube
ALONG = frame((0, 0, 0), (0, 1, 0), (0, 0, 1))
BACKWARD = frame((0, 0, 0), (0, -1, 0), (0, 0, 1))


def circle(radius, count, z=0.0):
    return [(radius * math.cos(2 * math.pi * k / count), radius * math.sin(2 * math.pi * k / count), z)
            for k in range(count)]


def bent(points, radius, steps):
    """A polyline with its corners rounded."""
    pts = [Vector(p) for p in points]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        d, e = (a - b).normalized(), (c - b).normalized()
        half = d.angle(e) / 2
        centre = b + (d + e).normalized() * (radius / math.sin(half))
        start, end = (b + x * (radius / math.tan(half)) - centre for x in (d, e))
        whole = start.angle(end)
        for k in range(steps + 1):
            t = k / steps
            out.append(centre + (start * math.sin((1 - t) * whole) + end * math.sin(t * whole)) / math.sin(whole))
    return out + [pts[-1]]


class Solid(Shape):
    def turned(self, profile, sides, key, place=None, weight=1.0, sharp=50, skip=(), dent=None):
        """A lathe, (radius, z) from the foot up, with its wall laid out as one straight strip of texture.

        skip leaves out hidden steps of the profile; dent(angle, z) is taken off the radius."""
        bm, rings, faces, run = self.bm, [], [], [0.0]
        for r, z in profile:
            ring = []
            for k in range(sides if r else 1):
                a = 2 * math.pi * k / sides
                rr = r - (dent(a, z) if dent and r else 0.0)
                ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
            rings.append(ring)
        for a, b in zip(profile, profile[1:]):
            run.append(run[-1] + math.dist(a, b))
        around = 2 * math.pi * max(r for r, _ in profile) / sides
        for n, (a, b) in enumerate(zip(rings, rings[1:])):
            if n in skip:
                continue
            for i in range(sides):
                j = (i + 1) % sides
                quad = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
                f = bm.faces.new(list(dict.fromkeys(quad)))
                if len(f.verts) == 4:
                    f[self.laid] = 1
                    for loop, uv in zip(f.loops, ((i, n), (i + 1, n), (i + 1, n + 1), (i, n + 1))):
                        loop[self.own].uv = (uv[0] * around, run[uv[1]])
                faces.append(f)
        for v in [v for ring in rings for v in ring if not v.link_faces]:
            bm.verts.remove(v)
        return self._finish(faces, key, weight, place, sharp, flip=False)

    def skirt(self, lower, upper, key, place=None, weight=1.0):
        """The plain slope that stands for a weld on the low mesh."""
        return self.loft([lower, upper], key, first=False, last=False, place=place, weight=weight, sharp=60)

    def bead(self, path, radius, key, place=None, pitch=2.7):
        """A rippled weld run round a closed path; only the high source carries it."""
        bm = self.bm
        pts = [Vector(p) for p in path]
        length = sum((b - a).length for a, b in zip(pts, pts[1:] + pts[:1]))
        ripples = max(6, round(length / pitch))
        fine, n = [], ripples * 6
        total, i, seg = 0.0, 0, (pts[1] - pts[0]).length
        for k in range(n):
            want = length * k / n
            while want > total + seg and i < len(pts) - 1:
                total, i = total + seg, i + 1
                seg = (pts[(i + 1) % len(pts)] - pts[i]).length
            fine.append(pts[i].lerp(pts[(i + 1) % len(pts)], min(1.0, (want - total) / seg)))
        middle = sum(fine, Vector()) / n
        rings = []
        for k, p in enumerate(fine):
            t = (fine[(k + 1) % n] - fine[k - 1]).normalized()
            out = (p - middle)
            out = (out - t * out.dot(t)).normalized()
            up = t.cross(out)
            f = (k % 6) / 6
            which = k // 6
            r = radius * (0.84 + 0.2 * math.sqrt(max(0.0, 1 - (2 * f - 1) ** 2)) + 0.06 * math.sin(which * 2.3))
            shift = out * (0.10 * radius * math.sin(which * 1.7))
            rings.append([bm.verts.new(p + shift + r * (math.cos(a) * out + math.sin(a) * up))
                          for a in (2 * math.pi * j / 12 for j in range(12))])
        faces = []
        for a, b in zip(rings, rings[1:] + rings[:1]):
            faces += [bm.faces.new((a[j], a[(j + 1) % 12], b[(j + 1) % 12], b[j])) for j in range(12)]
        return self._finish(faces, key, 1.0, place, 80)
