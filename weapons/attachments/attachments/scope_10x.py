"""A fixed 10x military scope of the 1980s with a 30 mm tube and a 42 mm front lens, in two steel rings
that clamp on cross-slotted bases.

Lengths and diameters are read from a side picture of an M24 at the rifle's own scale, without the lens
covers it wears there. How far the side dials stand out and the rings' shape across the rifle are
judged. No maker's marks are shown.

Origin: the top of the bases, midway between the rings, on the middle plane. The tube runs along Y, its
front lens towards -Y, with its axis `height` above the bases. A base is up to 2 * BASE_HALF wide.
"""
import math
from dataclasses import dataclass

from weapon_kit import mesh

from .placing import fitted
from .scope_3x9 import HuntingScope
from .shading import material

mm = mesh.mm_
BASE_HALF = 10.4
SEGS = 24


@dataclass(frozen=True)
class FixedScope(HuntingScope):
    """Sizes in mm, as in DayScope."""
    tube: float = 30.0
    objective: float = 54.0
    objective_length: float = 37.0
    objective_taper: float = 71.0
    eyepiece: float = 42.8
    eyepiece_length: float = 68.0
    front: float = 185.0
    rear: float = 149.0
    ring_spacing: float = 116.7
    ring_width: float = 15.8
    turret_at: float = -4.2
    turret: float = 29.4
    turret_height: float = 34.0
    height: float = 20.9

    def place(self, collection, prefix, at, parent=None):
        black, dial, lens = material("Scope10xBlack"), material("Scope10xDial"), material("Lens")
        base = prefix + "_" + self.name
        rings = fitted(base + "Rings", collection, self._rings, material("Scope10xRings"), at, parent)
        self._crease(rings, 30)
        self._crease(fitted(base, collection, self._body, [black, lens], at, rings), 28)
        self._crease(fitted(base + "Dials", collection, self._dials, dial, at, rings), 32)
        return rings

    def _body(self, bm):
        r, o, e = self.tube / 2, self.objective / 2, self.eyepiece / 2
        f, b = -self.front, self.rear
        bell, thin = f + self.objective_length, f + self.objective_length + self.objective_taper
        lock = b - self.eyepiece_length  # the front of the eyepiece's locking ring
        glass, back = f + 9.0, b - 7.0
        self._turned(bm, [
            (glass, 0.0), (glass, 21.4), (f + 1.0, 23.6), (f, 24.2), (f, o - 0.8), (f + 0.8, o), (f + 20.0, o), (f + 20.8, o - 0.6),
            (f + 21.6, o), (bell - 3.0, o), (bell + 4.0, o - 0.8), (thin - 9.0, r + 0.9), (thin + 4.0, r), (lock, r), (lock + 0.2, r + 2.4), (lock + 0.8, r + 2.9),
            (lock + 5.4, r + 2.9), (lock + 6.0, r + 2.3), (b - 14.0, e), (b - 0.8, e), (b, e - 0.8), (b, 18.4), (back, 17.2), (back, 0.0)], 30)
        for face in bm.faces:
            ys = [v.co.y for v in face.verts]
            if max(ys) - min(ys) < 1e-7 and min(abs(ys[0] - mm(t)) for t in (glass, back)) < 1e-6:
                face.material_index = 1
        self._saddle(bm)

    def _saddle(self, bm):
        """The swelling in the tube that carries the three dials."""
        r, y = self.tube / 2, -self.turret_at
        rings = []
        for t, k, n in ((-20.6, r - 1.4, 2.0), (-18.6, r + 0.9, 2.05), (-11.5, r + 2.8, 2.3), (11.5, r + 2.8, 2.3), (18.6, r + 0.9, 2.05), (20.6, r - 1.4, 2.0)):
            ring = []
            for i in range(SEGS):
                a = 2 * math.pi * i / SEGS
                c, s = math.cos(a), math.sin(a)
                ring.append((mm(k * math.copysign(abs(c) ** (2 / n), c)), mm(y + t), mm(self.height + k * math.copysign(abs(s) ** (2 / n), s))))
            rings.append(ring)
        mesh.loft(bm, rings)

    def _dials(self, bm):
        """Elevation on top, windage on the right and focus on the left."""
        y, z, r, k, top = -mm(self.turret_at), mm(self.height), self.turret / 2, self.tube / 2 + 2.8, self.turret_height

        def knob(axis, line):
            mesh.lathe(bm, [(mm(t), mm(q)) for t, q in line], (0, y, z), axis, SEGS)
        knob((0, 0, 1), [(k - 7, r - 0.8), (k - 0.6, r - 0.8), (k - 0.2, r), (top - 9.0, r), (top - 8.4, r + 0.9), (top - 1.2, r + 0.9), (top, r - 0.3), (top, 0.0)])
        for side in (1, -1):
            knob((side, 0, 0), [(k - 7, r - 0.6), (k + 5.6, r - 0.6), (k + 6.2, r + 0.4), (k + 13.6, r + 0.4), (k + 15.0, r - 1.0), (k + 15.0, 10.8), (k + 13.8, 10.3),
                                (k + 13.8, 0.0)])

    def _rings(self, bm):
        r, z = self.tube / 2, self.height
        w, s, e = self.ring_width, self.ring_spacing / 2, BASE_HALF
        for m in (-s, s):
            a, b = mm(m - w / 2), mm(m + w / 2)
            mesh.lathe(bm, [(0, mm(r - 0.1)), (0, mm(r + 2.5)), (mm(0.5), mm(r + 3.0)), (b - a - mm(0.5), mm(r + 3.0)), (b - a, mm(r + 2.5)), (b - a, mm(r - 0.1))],
                       (0, a, mm(z)), (0, 1, 0), SEGS, closed=True)
            # the foot stands on the base and a claw each side takes hold of its edges
            foot = [(e - 1.6, -5.6), (e + 2.2, -5.6), (e + 3.2, -4.6), (e + 3.2, 5.6), (r + 1.6, 9.6), (r + 4.6, z - 5.4), (r + 4.6, z - 0.4), (r + 1.0, z - 0.4)]
            foot += [((r + 1.2) * math.sin(t), z - (r + 1.2) * math.cos(t)) for t in (1.2, 0.8, 0.4, 0.0)]
            inner = [(-e - 0.3, -3.6), (-e - 0.3, 0.1), (e + 0.3, 0.1), (e + 0.3, -3.6)]
            sec = foot + [(-x, v) for x, v in reversed(foot[:-1])] + inner
            mesh.extrude_y(bm, [(mm(x), mm(v)) for x, v in sec], a + mm(1.2), b - mm(1.2))
            for side in (1, -1):
                x0, x1 = sorted((side * mm(r - 1.4), side * mm(r + 4.6)))
                mesh.box(bm, (x0, a + mm(1.2), mm(z + 0.6)), (x1, b - mm(1.2), mm(z + 5.6)))
                for t in (-3.9, 3.9):
                    mesh.lathe(bm, [(-mm(0.4), mm(2.0)), (mm(1.8), mm(1.9))], (side * mm(r + 2.4), mm(m + t), mm(z + 5.6)), (0, 0, 1), 8)
            # the cross bolt: a nut on the right, its head on the left
            mesh.lathe(bm, [(-mm(1), mm(5.0)), (mm(2.6), mm(5.0)), (mm(3.4), mm(4.2)), (mm(3.4), mm(2.7)), (mm(4.8), mm(2.4))], (-mm(e + 3.2), mm(m), mm(1.0)), (-1, 0, 0), 6)
            mesh.lathe(bm, [(-mm(1), mm(3.8)), (mm(1.8), mm(3.8)), (mm(2.4), mm(3.2))], (mm(e + 3.2), mm(m), mm(1.0)), (1, 0, 0), 14)


SCOPE = FixedScope("Scope10x")
