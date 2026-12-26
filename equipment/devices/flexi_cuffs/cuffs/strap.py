"""One strap as a flat bar swept along its path: ridged on the inside, tapered at the tail."""
import bmesh
import numpy as np
from mathutils import Vector

from . import paths, sizes as z

OUTER, UPPER, INNER, LOWER = range(4)


def half_width(s):
    left = paths.STRAP - s
    t = np.clip(left / z.TAPER, 0, 1)
    h = (z.TIP_WIDTH + (z.WIDTH - z.TIP_WIDTH) * t) / 2
    return h - np.where(left < 1.8, 1.0 * (1 - left / 1.8) ** 2, 0.0)


def thick(s):
    return z.TIP_THICK + (z.THICK - z.TIP_THICK) * np.clip((paths.STRAP - s) / 14.0, 0, 1)


class Line:
    """A path with its directions: along it, towards the inside of the loop, and across the strap."""

    def __init__(self, path):
        self.p = path
        self.s = paths.run(path) * (paths.STRAP / paths.length(path))
        t = np.gradient(path, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        n = np.column_stack([-t[:, 1], t[:, 0], np.zeros(len(t))])
        n /= np.linalg.norm(n, axis=1)[:, None]
        self.t, self.n, self.b = t, n, np.cross(t, n)

    def at(self, s):
        pick = lambda a: Vector([np.interp(s, self.s, a[:, k]) for k in range(3)])
        return pick(self.p), pick(self.n).normalized(), pick(self.b).normalized()

    def stops(self, must, sag, turn):
        """As few cross-sections as keep the outline within sag millimetres and turn degrees of the true curve."""
        keep = [int(np.abs(self.s - m).argmin()) for m in sorted({0.0, paths.STRAP, *must})]
        out, limit = [keep[0]], np.cos(np.radians(turn))
        for a, b in zip(keep, keep[1:]):
            need, i = 1, a
            while i < b:
                i, need = self._reach(i, b, sag, limit), need + 1
            need -= 1
            lo, hi = 0.0, 1.0
            for _ in range(12):     # even out the last short step
                mid = (lo + hi) / 2
                i, n = a, 0
                while i < b:
                    i, n = self._reach(i, b, sag * mid, np.cos(np.radians(turn * mid))), n + 1
                lo, hi = (lo, mid) if n <= need else (mid, hi)
            i = a
            while i < b:
                i = self._reach(i, b, sag * hi, np.cos(np.radians(turn * hi)))
                out.append(i)
        return [float(self.s[i]) for i in out]

    def _reach(self, i, last, sag, limit):
        j = i + 1
        while j < last:
            k = j + 1
            chord = self.p[k] - self.p[i]
            off = self.p[i:k + 1] - self.p[i]
            along = chord / np.linalg.norm(chord)
            away = np.linalg.norm(off - np.outer(off @ along, along), axis=1).max()
            if away > sag or self.t[i] @ self.t[k] < limit:
                break
            j = k
        return j


def low(path, sheet, which, sag=0.22, turn=24.0, caps=True, turned=False):
    """The game mesh. turned swings it half round about v, for the left-hand strap."""
    line, bm = Line(path), bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    must = [*sheet.cuts, paths.STRAP - z.TAPER, paths.STRAP - 1.8]
    stops = line.stops(must, sag, turn)
    rings = []
    for s in stops:
        p, n, b = line.at(s)
        h, t = float(half_width(s)), float(thick(s)) / 2
        rings.append([bm.verts.new(p + b * x + n * y) for x, y in ((-h, -t), (h, -t), (h, t), (-h, t))])
    for (a, ra), (c, rc) in zip(zip(stops, rings), zip(stops[1:], rings[1:])):
        for side in range(4):
            k = (side + 1) % 4
            f = bm.faces.new((ra[side], rc[side], rc[k], ra[k]))
            for loop, (s, end) in zip(f.loops, ((a, 0), (c, 0), (c, 1), (a, 1))):
                loop[uv].uv = sheet.strap(which, (a + c) / 2, s, side, end)
            f.smooth = True
    for e in bm.edges:
        ends = [i for i, r in enumerate(rings) if e.verts[0] in r or e.verts[1] in r]
        e.smooth = len(ends) == 1
    if caps:
        for ring, s, inward in ((rings[0], stops[0], 1), (rings[-1], stops[-1], -1)):
            f = bm.faces.new(ring if inward == 1 else ring[::-1])
            for loop in f.loops:
                i = ring.index(loop.vert)
                loop[uv].uv = sheet.strap(which, s + inward * 0.1, s + inward * (z.THICK if i in (2, 3) else 0), OUTER, i in (1, 2))
            for e in f.edges:
                e.smooth = False
    if turned:
        for v in bm.verts:
            v.co.x, v.co.z = -v.co.x, -v.co.z
    return bm


def high(at_v):
    """The fine strap laid out straight along x, for the bake: rounded edges and a ridge every pitch."""
    bm = bmesh.new()
    r, rail = 0.35, 1.25
    arc = [(r * (1 - np.sin(a)), r * (1 - np.cos(a))) for a in np.radians((0, 30, 60, 90))]   # in from each corner
    end = paths.STRAP
    ridged = (z.RIDGES_FROM, end - 9.0)
    stops = {round(float(x), 3): 0.0 for x in [0, 10, 20, 30, end - 6, end - 3, *np.linspace(end - 1.8, end, 7)]}
    k = 0
    while ridged[0] + (k + 1) * z.RIDGE_PITCH < ridged[1]:
        for part, deep in ((0.0, 0.0), (0.14, 0.0), (0.30, 1.0), (0.42, 1.0)):
            stops[round(ridged[0] + (k + part) * z.RIDGE_PITCH, 3)] = deep
        k += 1
    rings = []
    for s in sorted(stops):
        h, t, d = float(half_width(s)), float(thick(s)) / 2, stops[s] * z.RIDGE_DEPTH
        pts = [(-h + b, -t + a) for a, b in arc] + [(-h + r + 0.3, -t), (h - r - 0.3, -t)] + [(h - a, -t + b) for a, b in arc] \
            + [(h - b, t - a) for a, b in arc] + [(h - rail, t), (h - rail - 0.2, t - d), (-h + rail + 0.2, t - d), (-h + rail, t)] \
            + [(-h + a, t - b) for a, b in arc]
        rings.append([bm.verts.new((s, at_v + y, x)) for x, y in pts])
    n = len(rings[0])
    for a, c in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], c[(i + 1) % n], c[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def straight(at_v):
    s = np.linspace(0, paths.STRAP, int(paths.STRAP / 0.25))
    return np.column_stack([s, np.full_like(s, at_v), np.zeros_like(s)])
