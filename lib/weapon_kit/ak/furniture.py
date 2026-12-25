"""Wood and its fittings: shoulder stock, pistol grip and handguards."""
from .. import grip as kit_grip
from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import lerp_line, oval


class Stock:
    """A fixed stock lofted square to its own line. `top` and `foot` are (y, z) lines from front to
    butt, `shape` is (y at the comb, half width, squareness, how much narrower the comb is), and
    `lean` how far forward each section's foot stands for a metre of its height. A squareness of 2
    is an ellipse; a butt is about 3."""

    def __init__(self, top, foot, shape, lean, count=32):
        self.top, self.foot, self.shape, self.lean, self.count = top, foot, shape, lean, count

    def ring(self, y, grow=0.0):
        z1 = lerp_line(self.top, y)
        z0 = z1
        for _ in range(12):
            z0 = lerp_line(self.foot, y - self.lean * (z1 - z0))
        half, square, slim = (lerp_line([(s[0], s[k]) for s in self.shape], y) for k in (1, 2, 3))
        out = []
        for x, _, z in oval(0, half + grow, z0 - grow, z1 + grow, square, self.count):
            t = (z - z0) / (z1 - z0)
            x *= 1 - slim * max(0.0, t - 0.35) / 0.65
            out.append((x, y - self.lean * (z1 - z), z))
        return out

    def build(self, bm, ys):
        mesh.loft(bm, [self.ring(y) for y in ys])

    def plate(self, bm, y, thick, hollow, grow=mm(0.3), edge=mm(1.4)):
        """The butt plate behind the comb's end at y, dished by `hollow`."""
        ring = self.ring(y, grow)
        cz = (min(p[2] for p in ring) + max(p[2] for p in ring)) / 2
        cy = y - self.lean * (lerp_line(self.top, y) - cz)

        def at(k, back):
            return [(x * k, cy + (py - cy) * k + back, cz + (z - cz) * k) for x, py, z in ring]
        half = max(p[0] for p in ring)
        rim = 1 - edge / half
        rings = [at(1.0, 0.0), at(1.0, thick - edge), at(1 - 0.35 * (1 - rim), thick - edge * 0.35), at(rim, thick)]
        rings += [at(k, thick - hollow * (1 - (k / rim) ** 2)) for k in (0.7, 0.45, 0.2)]
        mesh.loft(bm, rings)

    def _round(self, y, x):
        """How far the stock's top falls away at x from its middle."""
        ring = sorted((p for p in self.ring(y) if p[0] >= -1e-6), key=lambda p: -p[2])
        for a, b in zip(ring, ring[1:]):
            if a[0] <= abs(x) <= b[0]:
                return ring[0][2] - a[2] - (b[2] - a[2]) * (abs(x) - a[0]) / (b[0] - a[0])
        return ring[0][2] - ring[-1][2]

    def tang(self, bm, y0, y1, half, proud, sink=mm(2.5), steps=5):
        """A steel strap let into the stock's top from the receiver, rounded over with the comb. The
        same shape a little wider and taller is the cutter for its inlet."""
        rings = []
        for i in range(steps):
            y = y0 + (y1 - y0) * i / (steps - 1)
            z = lerp_line(self.top, y)
            w = half if i < steps - 1 else half * 0.72
            xs = [w * k for k in (-1, -0.6, -0.2, 0.2, 0.6, 1)]
            over = [(x, y, z + proud - self._round(y, x) * 0.8) for x in xs]
            rings.append(over + [(w, y, z - sink - mm(2)), (-w, y, z - sink - mm(2))])
        mesh.loft(bm, rings)


def grip(bm, stations, square=2.5, count=28):
    """stations: (front strap, back strap, half width) from the receiver down to the heel."""
    kit_grip.grip(bm, stations, square=square, egg=0.08, count=count)


def guard(bm, stations, corner=7):
    """A handguard's half: (y, foot z, top z, half width, foot radius, top radius)."""
    mesh.loft(bm, [mesh.rounded_rect(*s, corner) for s in stations])


def notches(bm, spans, z, deep, ease, half=mm(40), up=True):
    """Cutters for the gaps between the two halves: `spans` of y, `ease` the length of each end's
    slope, cut `deep` from the edge at z."""
    s = 1 if up else -1
    for y0, y1 in spans:
        line = [(y0, z - s * mm(3)), (y0, z), (y0 + ease, z + s * deep), (y1 - ease, z + s * deep), (y1, z),
                (y1, z - s * mm(3))]
        mesh.prism(bm, line, -half, half)
