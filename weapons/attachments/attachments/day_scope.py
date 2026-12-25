"""A large day scope of the 1990s in two rings on a one-piece mount for an accessory rail.

`DayScope` takes the sizes, so other rifles can have a scope of the same family; each set of sizes is
its own shared set with its own bake. DAY56 is traced from a side picture of a 5-25x56 on an Arctic
Warfare, whose 34 mm tube and 56 mm objective agree with the rifle's scale. How far the side dials
stand out is judged from three-quarter pictures. No maker's marks are shown.

Origin: the top of the rail, at the middle of the mount, on the middle plane. The tube runs along Y,
its objective towards -Y, with its axis `height` above the rail.
"""
from dataclasses import dataclass

import math

from weapon_kit import mesh
from weapon_kit.rail import HALF as RAIL_HALF
from weapon_kit.scene import finish

from .placing import fitted
from .shading import material

mm = mesh.mm_
SEGS = 28


@dataclass(frozen=True)
class DayScope:
    """Sizes in mm. Lengths along the tube are measured from the middle of the mount."""
    name: str
    tube: float = 34.0
    objective: float = 60.6  # the bell's outside diameter
    objective_length: float = 82.0  # of the straight part, rim and all
    objective_taper: float = 86.0
    eyepiece: float = 40.2
    eyepiece_length: float = 100.6  # with the power ring
    front: float = 234.0  # from the middle of the mount to the front rim
    rear: float = 195.5
    ring_spacing: float = 98.7  # between the rings' middles
    ring_width: float = 19.0
    turret_at: float = 2.0  # in front of the middle of the mount
    turret: float = 32.6
    turret_height: float = 54.3  # above the axis
    height: float = 35.1

    @property
    def set_name(self):
        return self.name

    def place(self, collection, prefix, at, parent=None):
        body, dial, lens = material("DayScopeBlack"), material("DayScopeDial"), material("Lens")
        base = prefix + "_" + self.name
        mount = fitted(base + "Mount", collection, self._mount, material("DayScopeMount"), at, parent)
        self._crease(mount, 30)
        self._crease(fitted(base, collection, self._body, [body, lens], at, mount), 28)
        self._crease(fitted(base + "Dials", collection, self._dials, dial, at, mount), 32)
        return mount

    @staticmethod
    def _crease(ob, angle):
        finish(ob, mm(0.2), segments=1, angle=179)
        ob.modifiers.remove(ob.modifiers["Bevel"])
        ob.data.set_sharp_from_angle(angle=math.radians(angle))

    def _turned(self, bm, line, segs=SEGS):
        """(mm behind the middle, radius in mm) about the axis."""
        t0 = line[0][0]
        mesh.lathe(bm, [(mm(t - t0), mm(r)) for t, r in line], (0, mm(t0), mm(self.height)), (0, 1, 0), segs)

    def _body(self, bm):
        r, o, e = self.tube / 2, self.objective / 2, self.eyepiece / 2
        f, b = -self.front, self.rear
        bell, thin = f + self.objective_length, f + self.objective_length + self.objective_taper
        eye = b - self.eyepiece_length
        ring = eye + 20.0
        glass, back = o - 3.0, e - 3.6
        self._turned(bm, [
            (f + 9.0, 0.0), (f + 9.0, glass - 0.4), (f, glass + 0.6), (f, o + 1.0), (f + 0.8, o + 1.7), (f + 30.0, o + 1.5),
            (f + 30.4, o), (bell - 4.0, o), (bell + 4.0, o - 1.0), (thin - 6.0, r + 0.6), (thin + 3.0, r), (eye - 33.4, r),
            (eye - 33.0, r + 0.5), (eye - 4.6, r + 0.9), (eye + 4.0, e + 1.2), (ring - 0.6, e + 1.2), (ring, e),
            (b - 25.0, e), (b - 24.6, e + 0.7), (b - 1.0, e + 0.7), (b, e - 0.2), (b, back + 0.6), (b - 7.0, back),
            (b - 7.0, 0.0)])
        for face in bm.faces:
            ys = [v.co.y for v in face.verts]
            if max(ys) - min(ys) < 1e-7 and min(abs(ys[0] - mm(t)) for t in (f + 9.0, b - 7.0)) < 1e-6:
                face.material_index = 1
        self._housing(bm)
        self._grips(bm, eye + 5.6, ring - 1.4, e + 1.2)

    def _housing(self, bm):
        """The swelling in the middle that carries the dials."""
        r, y = self.tube / 2, -self.turret_at
        rings = []
        for t, k, n in ((-22.6, r - 1.6, 2.0), (-20.6, r + 0.8, 2.1), (-15.0, r + 4.6, 2.5), (15.0, r + 4.6, 2.5),
                        (20.6, r + 0.8, 2.1), (22.6, r - 1.6, 2.0)):
            ring = []
            for i in range(24):
                a = 2 * math.pi * i / 24
                c, s = math.cos(a), math.sin(a)
                ring.append((mm(k * math.copysign(abs(c) ** (2 / n), c)), mm(y + t),
                             mm(self.height + k * math.copysign(abs(s) ** (2 / n), s))))
            rings.append(ring)
        mesh.loft(bm, rings)

    def _grips(self, bm, t0, t1, r):
        """Raised ribs round the power ring."""
        n = 12
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            rings = []
            for t, w, h in ((t0, 1.4, -0.3), (t0 + 2.6, 2.6, 1.1), (t1, 2.6, 1.0)):
                section = ((-w, r - 1.2), (-w * 0.7, r + h), (w * 0.7, r + h), (w, r - 1.2))
                rings.append([(mm(u[0] * d + v[0] * s), mm(t), mm(self.height + u[1] * d + v[1] * s)) for s, d in section])
            mesh.loft(bm, rings)

    def _dials(self, bm):
        """Elevation on top, windage on the right, and the parallax drum on the left."""
        y, z, r, k = -mm(self.turret_at), mm(self.height), self.turret / 2, self.tube / 2 + 4.6
        top = self.turret_height

        def knob(axis, line):
            mesh.lathe(bm, [(mm(t), mm(q)) for t, q in line], (0, y, z), axis, 24)
        knob((0, 0, 1), [(k - 5, r - 1.0), (k + 1.0, r - 1.0), (k + 1.4, r), (top - 12.4, r), (top - 11.9, r + 1.1),
                         (top - 6.4, r + 1.1), (top - 5.8, r + 0.4), (top - 5.6, r - 3.9), (top - 0.8, r - 3.9),
                         (top, r - 4.7), (top, 0.0)])
        knob((-1, 0, 0), [(k - 5, r - 0.6), (k + 1.2, r - 0.6), (k + 1.6, r + 0.9), (k + 14.2, r + 0.9), (k + 15.0, r + 0.2),
                          (k + 15.0, 0.0)])
        knob((1, 0, 0), [(k - 5, r - 0.6), (k + 1.2, r - 0.6), (k + 1.6, r + 0.9), (k + 15.2, r + 0.9), (k + 16.0, r + 0.2),
                         (k + 16.0, 0.0)])

    def _mount(self, bm):
        r, z = self.tube / 2, self.height
        w, s = self.ring_width, self.ring_spacing / 2
        half, low = 15.2, 13.2
        # a solid block over the rail, with a lip under each of its edges
        y0, y1 = -mm(s + w / 2 + 0.2), mm(s + w / 2 + 0.2)
        rail = RAIL_HALF * 1000
        sec = [(half, -5.4), (half, low - 1.0), (half - 1.0, low), (-half + 1.0, low), (-half, low - 1.0), (-half, -5.4),
               (-rail + 0.9, -5.4), (-rail - 0.4, -4.0), (-rail - 0.4, 0.1), (rail + 0.4, 0.1), (rail + 0.4, -4.0),
               (rail - 0.9, -5.4)]
        mesh.extrude_y(bm, [(mm(x), mm(v)) for x, v in sec], y0, y1)
        for m in (-s, s):
            a, b = mm(m - w / 2), mm(m + w / 2)
            mesh.lathe(bm, [(0, mm(r - 0.1)), (0, mm(r + 3.4)), (b - a, mm(r + 3.4)), (b - a, mm(r - 0.1))], (0, a, mm(z)),
                       (0, 1, 0), SEGS, closed=True)
            post = [(13.6, low - 1.2), (13.6, z - r * 0.74), (r + 5.0, z - 5.6), (r + 5.0, z - 0.4), (r + 1.2, z - 0.4)]
            post += [((r + 1.8) * math.sin(a), z - (r + 1.8) * math.cos(a)) for a in (1.2, 0.8, 0.4, 0.0)]
            sec = post + [(-x, v) for x, v in reversed(post[:-1])]
            mesh.extrude_y(bm, [(mm(x), mm(v)) for x, v in sec], a + mm(1.2), b - mm(1.2))
            for side in (1, -1):
                x0, x1 = sorted((side * mm(r - 0.8), side * mm(r + 5.0)))
                mesh.box(bm, (x0, a + mm(1.2), mm(z + 0.5)), (x1, b - mm(1.2), mm(z + 5.0)))
                for t in (-4.9, 4.9):
                    mesh.lathe(bm, [(-mm(1), mm(2.1)), (mm(2.6), mm(2.0))],
                               (side * mm(r + 2.1), mm(m + t), mm(z + 5.0)), (0, 0, 1), 6)
        # the cross bolts that pull it onto the rail
        for t in (-s + 1.0, 0.0, s + 0.6):
            for side in (1, -1):
                mesh.lathe(bm, [(-mm(1), mm(3.5)), (mm(1.3), mm(3.5)), (mm(1.7), mm(3.1))], (side * mm(half), mm(t), mm(5.0)),
                           (side, 0, 0), 12)


DAY56 = DayScope("DayScope56")
