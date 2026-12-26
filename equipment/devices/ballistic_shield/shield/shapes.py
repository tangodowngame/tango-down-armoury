"""Flat building blocks that carry their own UVs in millimetres: lofts between rounded rectangles, and sweeps."""
import math

import bmesh
import bpy
from mathutils import Vector

from . import frame as F

SPLIT = math.cos(math.radians(50.0))


def rrect(hw, hh, r, n):
    pts = []
    for (sx, sy), start in (((1, 1), 0.0), ((-1, 1), 0.5), ((-1, -1), 1.0), ((1, -1), 1.5)):
        for k in range(n + 1):
            a = math.pi * (start + 0.5 * k / n)
            pts.append((sx * (hw - r) + r * math.cos(a), sy * (hh - r) + r * math.sin(a)))
    return pts


def circle(r, n):
    return [(r * math.cos(2 * math.pi * (k + 0.5) / n), r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]


class Piece:
    """One bmesh in flat millimetres. Layers: uv in mm, `loc` (what the finishes are drawn on: across and up in
    X and Y, out of the face in Z), `isl` and `kind`."""
    islands = 0

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.loc = self.bm.verts.layers.float_vector.new("loc")
        self.isl = self.bm.faces.layers.int.new("isl")
        self.kind = self.bm.faces.layers.int.new("kind")

    @staticmethod
    def island():
        Piece.islands += 1
        return Piece.islands

    def face(self, verts, uvs, isl, kind=0):
        f = self.bm.faces.new(verts)
        for loop, uv in zip(f.loops, uvs):
            loop[self.uv].uv = uv
        f[self.isl], f[self.kind] = isl, kind
        return f

    def loft(self, rings, place=None, caps=(False, True), splits=(), kinds=(0, 0), local=False, whole=False):
        """rings: (points, d) in order; the bands between them are strips, a new one wherever the profile turns hard."""
        place = place or (lambda a, b: (a, b))
        n = len(rings[0][0])
        rows = []
        for pts, d in rings:
            row = []
            for a, b in pts:
                u, v = place(a, b)
                vert = self.bm.verts.new((u, d, v))
                vert[self.loc] = (a, b, d) if local else (u, v, d)
                row.append(vert)
            rows.append(row)
        steps = []
        for (p, d0), (q, d1) in zip(rings, rings[1:]):
            m = min(range(n), key=lambda i: p[i][1])
            inward = q[m][1] - p[m][1]
            steps.append((Vector((inward, d1 - d0)), sum(math.dist((*x, d0), (*y, d1)) for x, y in zip(p, q)) / n))
        groups = [[0]]
        for i in range(1, len(steps)):
            turn = steps[i - 1][0].normalized().dot(steps[i][0].normalized())
            groups[-1].append(i) if whole or turn > SPLIT else groups.append([i])
        order = [((splits[0] if splits else 0) + k) % n for k in range(n)]
        for group in groups if steps else []:
            ref = max((rings[i][0] for g in group for i in (g, g + 1)), key=lambda p: math.dist(p[0], p[n // 2]))
            s, isl, islands = 0.0, None, []
            for k in order:
                isl = self.island() if isl is None or k in splits else isl
                islands.append((k, (k + 1) % n, s, s + math.dist(ref[k], ref[(k + 1) % n]), isl))
                s = islands[-1][3]
            t = 0.0
            for i in group:
                wide = steps[i][1]
                for k, j, s0, s1, isl in islands:
                    self.face((rows[i][k], rows[i][j], rows[i + 1][j], rows[i + 1][k]),
                              ((s0, t), (s1, t), (s1, t + wide), (s0, t + wide)), isl, kinds[0])
                t += wide
        for wanted, row, (pts, _) in ((caps[0], rows[0], rings[0]), (caps[1], rows[-1], rings[-1])):
            if wanted:
                self.face(row, pts, self.island(), kinds[1])
        return self

    def sweep(self, stations, place, section, seam=0, ends=(False, False), base=0.0, kind=0):
        """stations: (a, d, turn, scale) along a path in the plane of `a` and d; section(scale) gives (b, out) points."""
        rows, s = [], [base]
        for k, (a, d, turn, scale) in enumerate(stations):
            if k:
                s.append(s[-1] + math.dist((a, d), stations[k - 1][:2]))
            pts = section(scale)
            row = []
            for b, out in pts:
                u, v = place(a - math.sin(turn) * out, b)
                vert = self.bm.verts.new((u, d + math.cos(turn) * out, v))
                vert[self.loc] = (s[k], b, out)
                row.append(vert)
            rows.append(row)
        n = len(rows[0])
        widest = max((section(st[3]) for st in stations), key=lambda p: sum(math.dist(p[i], p[i - 1]) for i in range(n)))
        t = [0.0]
        for i in range(n):
            t.append(t[-1] + math.dist(widest[(seam + i) % n], widest[(seam + i + 1) % n]))
        isl = self.island()
        for k in range(len(rows) - 1):
            for i in range(n):
                p, q = (seam + i) % n, (seam + i + 1) % n
                self.face((rows[k][p], rows[k][q], rows[k + 1][q], rows[k + 1][p]),
                          ((s[k], t[i]), (s[k], t[i + 1]), (s[k + 1], t[i + 1]), (s[k + 1], t[i])), isl, kind)
        for wanted, row, st in ((ends[0], rows[0], stations[0]), (ends[1], rows[-1], stations[-1])):
            if wanted:
                self.face(row, section(st[3]), self.island(), kind)
        return self

    def outward(self, direction):
        """Turn every face outwards: the one furthest along `direction` has to look that way."""
        d = Vector(direction).normalized()
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        top = max(self.bm.verts, key=lambda v: v.co.dot(d))
        f = max(top.link_faces, key=lambda f: abs(f.normal.dot(d)))
        if f.normal.dot(d) < 0:
            bmesh.ops.reverse_faces(self.bm, faces=self.bm.faces[:])
        return self


def merge(pieces):
    whole = Piece()
    for piece in pieces:
        mesh = bpy.data.meshes.new("piece")
        piece.bm.to_mesh(mesh)
        piece.bm.free()
        whole.bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)
    bm = whole.bm
    whole.uv, whole.loc = bm.loops.layers.uv["UVMap"], bm.verts.layers.float_vector["loc"]
    whole.isl, whole.kind = bm.faces.layers.int["isl"], bm.faces.layers.int["kind"]
    return whole


def bolt(place, a, b, base, top, r, n, side, dome=False, rows=1):
    """A round head from `base` to `top` (both d), its edge broken once on the plain mesh and rounded on the fine one."""
    rings = [(circle(r, n), base)]
    if dome:
        for k in range(rows):
            t = math.pi / 2 * (k + (0.55 if rows == 1 else 0.3)) / rows * (1.0 if rows == 1 else 0.97)
            rings.append((circle(r * math.cos(t), n), base + side * 1.0 + (top - base - side * 1.0) * math.sin(t)))
    else:
        for k in range(rows):
            t = k / max(rows - 1, 1) * math.pi / 2
            soft = 0.9 if rows > 1 else 0.0
            rings.append((circle(r - soft * (1 - math.cos(t)), n), top - side * soft * (1 - math.sin(t))))
    u, v = place(a, b)
    return Piece().loft(rings, F.shifted(u, v)).outward((0, side, 0))


def path(points, corners):
    """Points (a, d) joined by straight lines with each inner corner rounded: (radius, segments) per inner point."""
    out = [points[0]]
    for i, (r, n) in enumerate(corners, 1):
        p, q, w = (Vector(points[k]) for k in (i - 1, i, i + 1))
        e0, e1 = (p - q).normalized(), (w - q).normalized()
        half = e0.angle(e1) / 2
        reach = r / math.tan(half)
        c = q + (e0 + e1).normalized() * (r / math.sin(half))
        s0, s1 = q + e0 * reach - c, q + e1 * reach - c
        turn = math.pi - 2 * half
        sign = 1 if s0.x * s1.y - s0.y * s1.x > 0 else -1
        for k in range(n + 1):
            t = sign * turn * k / n
            out.append((c.x + s0.x * math.cos(t) - s0.y * math.sin(t), c.y + s0.x * math.sin(t) + s0.y * math.cos(t)))
    out.append(points[-1])
    return out


def turns(points):
    """The heading at each point of a path, for sweep's stations."""
    out = []
    for k in range(len(points)):
        a, b = points[max(k - 1, 0)], points[min(k + 1, len(points) - 1)]
        out.append(math.atan2(b[1] - a[1], b[0] - a[0]))
    return out
