"""A 3-9x hunting scope with a one inch tube and a 40 mm front lens, as fitted to sniper rifles from
the 1960s on, in two rings for a flat bar.

Lengths and diameters are read from side pictures of M21 rifles at the rifle's own scale; how far the
windage cap stands out to the side is a guess. No maker's marks are shown.

Origin: the top of the bar, midway between the rings, on the middle plane. The tube runs along Y, its
front lens towards -Y, with its axis `height` above the bar. The bar is up to 2 * BAR_HALF wide.
"""
import math
from dataclasses import dataclass

from weapon_kit import mesh

from .day_scope import DayScope
from .placing import fitted
from .shading import material

mm = mesh.mm_
BAR_HALF = 9.6
SEGS = 24


@dataclass(frozen=True)
class HuntingScope(DayScope):
    """Sizes in mm, as in DayScope."""
    tube: float = 25.4
    objective: float = 45.8
    objective_length: float = 34.0
    objective_taper: float = 73.0
    eyepiece: float = 40.6
    eyepiece_length: float = 86.0
    front: float = 172.0
    rear: float = 150.0
    ring_spacing: float = 96.5
    ring_width: float = 17.0
    turret_at: float = 16.5
    turret: float = 23.4
    turret_height: float = 25.0
    height: float = 15.0

    def place(self, collection, prefix, at, parent=None):
        black, lens = material("Scope3x9Black"), material("Lens")
        base = prefix + "_" + self.name
        rings = fitted(base + "Rings", collection, self._rings, material("DayScopeMount"), at, parent)
        self._crease(rings, 30)
        self._crease(fitted(base, collection, self._body, [black, lens], at, rings), 28)
        self._crease(fitted(base + "Dials", collection, self._dials, black, at, rings), 32)
        return rings

    def _body(self, bm):
        r, o, e = self.tube / 2, self.objective / 2, self.eyepiece / 2
        f, b = -self.front, self.rear
        bell, thin = f + self.objective_length, f + self.objective_length + self.objective_taper
        ring = b - self.eyepiece_length  # the front of the power ring
        glass, back = f + 8.0, b - 7.0
        self._turned(bm, [
            (glass, 0.0), (glass, 20.0), (f, 20.9), (f, o), (f + 0.7, o + 0.6), (f + 12.0, o + 0.6), (f + 12.5, o), (bell, o), (bell + 6.0, o - 1.0),
            (thin - 5.0, r + 0.6), (thin + 2.0, r), (ring - 0.6, r), (ring, r + 2.6), (ring + 3.6, e), (ring + 16.6, e),
            (ring + 17.2, e - 0.7), (ring + 17.4, r + 1.4), (ring + 36.0, r + 1.5), (ring + 47.0, e - 3.0), (ring + 54.0, e - 0.5),
            (ring + 57.0, e), (b - 0.8, e), (b, e - 0.7), (b, 17.6),
            (back, 16.6), (back, 0.0)], SEGS)
        for face in bm.faces:
            ys = [v.co.y for v in face.verts]
            if max(ys) - min(ys) < 1e-7 and min(abs(ys[0] - mm(t)) for t in (glass, back)) < 1e-6:
                face.material_index = 1
        self._saddle(bm)
        self._grips(bm, ring + 4.6, ring + 15.6, e)

    def _saddle(self, bm):
        """The swelling in the tube that carries the two capped dials."""
        r, y = self.tube / 2, -self.turret_at
        self._turned(bm, [(y - 17.0, r - 1.0), (y - 15.0, r + 1.0), (y - 11.5, r + 2.8), (y + 11.5, r + 2.8), (y + 15.0, r + 1.0), (y + 17.0, r - 1.0)], SEGS)

    def _dials(self, bm):
        """Elevation on top and windage on the right, each under a screw cap."""
        y, z, r, k = -mm(self.turret_at), mm(self.height), self.turret / 2, self.tube / 2 + 2.8
        for axis, top in (((0, 0, 1), self.turret_height), ((-1, 0, 0), self.turret_height - 1.0)):
            line = [(k - 6, r - 0.7), (k + 1.6, r - 0.7), (k + 1.8, r), (top - 0.9, r), (top, r - 0.9), (top, r - 3.2), (top - 0.6, r - 3.4),
                    (top - 0.6, 0.0)]
            mesh.lathe(bm, [(mm(t), mm(q)) for t, q in line], (0, y, z), axis, SEGS)

    def _rings(self, bm):
        r, z = self.tube / 2, self.height
        w, s = self.ring_width, self.ring_spacing / 2
        for m in (-s, s):
            a, b = mm(m - w / 2), mm(m + w / 2)
            mesh.lathe(bm, [(0, mm(r - 0.1)), (0, mm(r + 2.6)), (b - a, mm(r + 2.6)), (b - a, mm(r - 0.1))], (0, a, mm(z)), (0, 1, 0), SEGS, closed=True)
            # the lower half stands on the bar and grips its edges
            e = BAR_HALF
            post = [(e + 1.8, -4.6), (e + 1.8, 1.6), (r + 4.4, z - 5.0), (r + 4.4, z - 0.4), (r + 1.0, z - 0.4)]
            post += [((r + 1.2) * math.sin(t), z - (r + 1.2) * math.cos(t)) for t in (1.2, 0.8, 0.4, 0.0)]
            sec = post + [(-x, v) for x, v in reversed(post[:-1])] + [(-e, -4.6), (-e, 0.1), (e, 0.1), (e, -4.6)]
            mesh.extrude_y(bm, [(mm(x), mm(v)) for x, v in sec], a + mm(1.2), b - mm(1.2))
            for side in (1, -1):
                x0, x1 = sorted((side * mm(r - 1.4), side * mm(r + 4.4)))
                mesh.box(bm, (x0, a + mm(1.2), mm(z + 0.5)), (x1, b - mm(1.2), mm(z + 5.4)))
                for t in (-4.3, 4.3):
                    mesh.lathe(bm, [(-mm(0.2), mm(1.9)), (mm(1.3), mm(1.8))], (side * mm(r + 2.2), mm(m + t), mm(z + 5.4)), (0, 0, 1), 6)
                mesh.lathe(bm, [(-mm(0.4), mm(3.2)), (mm(1.6), mm(3.0))], (side * mm(e + 1.8), mm(m), -mm(1.6)), (side, 0, 0), 10)


SCOPE = HuntingScope("Scope3x9")
