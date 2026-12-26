import math

import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from weapon_kit.scene import part

from . import frame, reuse
from .frame import mm

COLLECTION = "Base_M16A4"
WALL = mm(3.0)
PANEL = mm(1.2)
LIP = mm(21.0)
RIB_FOOT, RIB_TOP = mm(1.5), mm(0.7)
SEAM = mm(0.25)
BAND, STRIP = 9.5, 72.0
PANEL_STEPS = 7
SHOULDER = ((0.0, mm(1.9)), (mm(0.6), mm(0.7)), (mm(2.0), 0.0))
VENT_WIDTH = 0.64
VENT_SEGS = 16


class Guard:
    """The sizes of one round handguard, in metres."""

    def __init__(self, rear, front, radii, rims, ribs, pitch, vents, vent_ends):
        self.rear, self.length, self.radii = rear, rear - front, radii
        self.rims, self.ribs, self.pitch = rims, ribs, pitch
        self.vents, self.vent_ends = vents, vent_ends

    def radius(self, t):
        r0, r1 = self.radii
        return r0 + (r1 - r0) * t / self.length

    def vent_places(self):
        a, b = self.vent_ends
        return [a + (self.length - a - b) * k / (self.vents - 1) for k in range(self.vents)]


RIFLE = Guard(mm(-175.6), mm(-465.8), (mm(31.0), mm(25.6)), (mm(10.8), mm(13.9)), 20, mm(12.74),
              14, (mm(29.0), mm(20.0)))


def _stations(g):
    """(distance from the rear, outer radius, panel depth there) from the rear forward."""
    rear_rim, front_rim = g.rims
    out = [(t, g.radius(t) - d, 0.0) for t, d in SHOULDER]
    out += [(rear_rim, None, 0.0), (rear_rim + mm(0.8), None, PANEL)]
    for k in range(1, g.ribs + 1):
        c = rear_rim + k * g.pitch
        out += [(c - RIB_FOOT, None, PANEL), (c - RIB_TOP, None, 0.0), (c + RIB_TOP, None, 0.0),
                (c + RIB_FOOT, None, PANEL)]
    f = g.length - front_rim
    out += [(f - mm(0.8), None, PANEL), (f, None, 0.0)]
    out += [(g.length - t, g.radius(g.length - t) - d, 0.0) for t, d in reversed(SHOULDER)]
    return [(t, g.radius(t) if r is None else r, d) for t, r, d in out]


class _Half:

    def __init__(self, bm, up, guard):
        self.bm, self.up, self.guard, self.made = bm, up, guard, {}

    def vert(self, x, t, z):
        key = (round(x * 1e6), round(t * 1e6), round(z * 1e6))
        if key not in self.made:
            self.made[key] = self.bm.verts.new((x, self.guard.rear - t, frame.BORE_Z + self.up * z))
        return self.made[key]

    def at(self, side, angle, t, r):
        if angle == 0.0:
            return self.vert(side * r, t, SEAM)
        a = math.radians(angle)
        return self.vert(side * r * math.cos(a), t, r * math.sin(a))

    def face(self, verts, material=0):
        vs = list(dict.fromkeys(verts))
        if len(vs) < 3:
            return
        f = self.bm.faces.new(vs)
        f.material_index = material

    def flat(self, r, edges, material):
        """The vent strip, a flat chord through the edge stations with the vents cut out."""
        c, s = math.cos(math.radians(STRIP)), math.sin(math.radians(STRIP))
        loop = [(-r(t) * c, t) for t in edges] + [(r(t) * c, t) for t in reversed(edges)]
        rings = []
        for u in self.guard.vent_places():
            k = self.guard.radius(u) * c * VENT_WIDTH
            rings.append([(k * math.cos(2 * math.pi * i / VENT_SEGS),
                           u + k * math.sin(2 * math.pi * i / VENT_SEGS))
                          for i in range(VENT_SEGS)])
        pts, links = list(loop), []
        for ring in rings:
            n = len(pts)
            pts += ring
            links += [(n + i, n + (i + 1) % VENT_SEGS) for i in range(VENT_SEGS)]
        _, _, tris, origin, *_ = delaunay_2d_cdt([Vector(p) for p in pts], links,
                                                 [list(range(len(loop)))], 1, 1e-9)
        co = [pts[ids[0]] for ids in origin]
        for tri in tris:
            x, t = (sum(co[i][k] for i in tri) / 3 for k in (0, 1))
            if any(math.hypot(x, t - u) < self.guard.radius(u) * c * VENT_WIDTH * 0.95
                   for u in self.guard.vent_places()):
                continue
            self.face([self.vert(*co[i], r(co[i][1]) * s) for i in tri], material)
        return [[self.vert(x, t, r(t) * s) for x, t in ring] for ring in rings]


def half(up, guard=RIFLE):
    def build(bm):
        h = _Half(bm, up, guard)
        st = _stations(guard)
        angles = [BAND + (STRIP - BAND) * k / PANEL_STEPS for k in range(PANEL_STEPS + 1)]
        full = [s for s in st if s[2] == 0.0]
        for side in (-1, 1):
            for (t0, r0, d0), (t1, r1, d1) in zip(st, st[1:]):
                for a0, a1 in zip(angles, angles[1:]):
                    h.face([h.at(side, a0, t0, r0 - d0), h.at(side, a1, t0, r0 - d0),
                            h.at(side, a1, t1, r1 - d1), h.at(side, a0, t1, r1 - d1)])
            for (t0, r0, _), (t1, r1, _) in zip(full, full[1:]):
                h.face([h.at(side, 0.0, t0, r0), h.at(side, BAND, t0, r0),
                        h.at(side, BAND, t1, r1), h.at(side, 0.0, t1, r1)])
            panels = [(st[i], st[i + 1], st[i + 2], st[i + 3]) for i in range(len(st) - 3)
                      if st[i][2] == 0.0 and st[i + 1][2] > 0.0]
            for a in (BAND, STRIP):
                for (t0, r0, _), (t1, r1, d1), (t2, r2, d2), (t3, r3, _) in panels:
                    h.face([h.at(side, a, t0, r0), h.at(side, a, t3, r3),
                            h.at(side, a, t2, r2 - d2), h.at(side, a, t1, r1 - d1)])
        for ends in (full[:3], full[-3:]):
            for (t0, r0, _), (t1, r1, _) in zip(ends, ends[1:]):
                h.face([h.at(-1, STRIP, t0, r0), h.at(1, STRIP, t0, r0),
                        h.at(1, STRIP, t1, r1), h.at(-1, STRIP, t1, r1)])
        ts = [s[0] for s in full[2:-2]]
        outer = h.flat(guard.radius, ts, 0)
        _liner(h, outer, full, angles)
    return build


def _liner(h, outer, full, angles):
    guard = h.guard

    def r(t):
        return LIP if t < mm(2.0) else guard.radius(t) - WALL
    ts = [0.0, mm(1.5), mm(3.0)] + [guard.length * k / guard.vents for k in range(1, guard.vents + 1)]
    ring = [0.0] + angles
    inner_angles = [ring[0], ring[4], ring[-1]]
    for side in (-1, 1):
        for a0, a1 in zip(inner_angles, inner_angles[1:]):
            for t0, t1 in zip(ts, ts[1:]):
                h.face([h.at(side, a0, t0, r(t0)), h.at(side, a1, t0, r(t0)),
                        h.at(side, a1, t1, r(t1)), h.at(side, a0, t1, r(t1))], 1)
        h.face([h.at(side, 0.0, t, q) for t, q, _ in full]
               + [h.at(side, 0.0, t, r(t)) for t in reversed(ts)])
    for t0, t1 in zip(ts[:2], ts[1:3]):
        h.face([h.at(-1, STRIP, t0, r(t0)), h.at(1, STRIP, t0, r(t0)),
                h.at(1, STRIP, t1, r(t1)), h.at(-1, STRIP, t1, r(t1))], 1)
    inner = h.flat(r, ts[2:], 1)
    for a, b in zip(outer, inner):
        for i in range(VENT_SEGS):
            j = (i + 1) % VENT_SEGS
            h.face([a[i], a[j], b[j], b[i]])
    for t, q in ((full[0][0], full[0][1]), (full[-1][0], full[-1][1])):
        for side in (-1, 1):
            for arc in (ring[:5], ring[4:]):
                h.face([h.at(side, a, t, q) for a in arc]
                       + [h.at(side, arc[-1], t, r(t)), h.at(side, arc[0], t, r(t))])
        h.face([h.at(1, STRIP, t, q), h.at(-1, STRIP, t, q),
                h.at(-1, STRIP, t, r(t)), h.at(1, STRIP, t, r(t))])
    long = [f for f in h.bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(h.bm, faces=long, quad_method="BEAUTY", ngon_method="BEAUTY")


def inside(face):
    """Faces only the vents show, which the texture set can spare density on."""
    c, n = face.calc_center_median(), face.normal
    return n.x * c.x + n.z * (c.z - frame.BORE_Z) < -0.3 * math.hypot(c.x, c.z - frame.BORE_Z)


def build():
    out = []
    for name, up in (("M16_HandguardTop", 1), ("M16_HandguardBottom", -1)):
        h = part(name, COLLECTION, half(up), ["M4_Polymer", "M4_Steel"])
        out.append(reuse.smooth(h, 30.0))
    return out
