"""Shapes common to HK's roller-delayed guns, with every position and size an argument."""
import math

from mathutils import Vector

from . import mesh
from .mesh import mm_ as mm

HOOD_LIP = mm(0.6)
STRAP_FILLET = mm(6)
SIDE_HOLES = (((0, 1, 0), mm(0.8)), ((-1, 0, 0), mm(1.1)), ((0, -1, 0), mm(1.4)))


def block_section(rb, rt, bore_z, tube_z):
    """The front sight block across the gun: a collar round the barrel (rb, at bore_z) joined
    to one round the cocking tube (rt, at tube_z)."""
    pts = [(rb * math.cos(a), bore_z + rb * math.sin(a))
           for a in (math.radians(-90 + 90 * k / 4) for k in range(5))]
    pts += [(rt * math.cos(a), tube_z + rt * math.sin(a))
            for a in (math.radians(90 * k / 4) for k in range(9))]
    pts += [(rb * math.cos(a), bore_z + rb * math.sin(a))
            for a in (math.radians(180 + 90 * k / 4) for k in range(5))]
    return pts[:-1]


def sight_hood(bm, y, length, z, r, r_in, segs=32, lip=HOOD_LIP):
    mesh.lathe(bm, [(0, r_in + lip), (0, r - lip), (lip, r), (length - lip, r),
                    (length, r - lip), (length, r_in + lip), (length - lip, r_in), (lip, r_in)],
               (0, y, z), (0, 1, 0), segs, closed=True)


def sight_post(bm, root, tip):
    """A tapered blade between two (y, z, half width, half depth) stations."""
    rings = []
    for y, z, w, d in (root, tip):
        rings.append([(-w, y - d, z), (w, y - d, z), (w, y + d, z), (-w, y + d, z)])
    mesh.loft(bm, rings)


def sight_drum(bm, centre, r, top, foot, segs=24, crown=mm(4)):
    prof = [(-mm(0.3), 0), (-mm(0.3), mm(6)), (foot, mm(6)), (foot, r - mm(0.5)),
            (foot + mm(0.5), r)]
    for k in range(5):
        a = math.radians(90 * k / 4)
        prof.append((top - crown + crown * math.sin(a), r - crown + crown * math.cos(a)))
    prof += [(top, 0)]
    mesh.lathe(bm, prof, centre, (0, 0, 1), segs)


def sight_drum_cuts(bm, centre, r, top, foot, wall, sight_z, holes=SIDE_HOLES):
    """The drum's hollow, its dished apertures, the open V to the right and the four click
    scallops."""
    x, y, z = centre
    inner = r - wall
    mesh.cylinder(bm, (x, y, z + mm(3.5)), (x, y, z + top - mm(2.4)), inner, 16)
    for d, hole in holes:
        a = (x + d[0] * (inner - mm(1)), y + d[1] * (inner - mm(1)), sight_z)
        b = (x + d[0] * (r + mm(2)), y + d[1] * (r + mm(2)), sight_z)
        mesh.cylinder(bm, a, b, hole, 10)
        mesh.lathe(bm, [(0, 0), (0, hole + mm(0.15)), (mm(1.9), mm(4.0)), (mm(3.5), mm(5.0)),
                        (mm(3.5), 0)], (x + d[0] * (r - mm(1.8)),
                                        y + d[1] * (r - mm(1.8)), sight_z), d, 12)
    over = z + top + mm(1)
    v = [(y - mm(3.2), over), (y + mm(3.2), over), (y, sight_z - mm(0.5))]
    mesh.prism(bm, v, inner - mm(1), r + mm(2))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        c = (x + math.cos(a) * (r + mm(1.6)), y + math.sin(a) * (r + mm(1.6)))
        mesh.cylinder(bm, (c[0], c[1], z + foot + mm(2.5)), (c[0], c[1], z + top + mm(1)),
                      mm(3), 8)


def _stadium(y0, y1, z0, z1, inset, steps):
    half = (z1 - z0) / 2 - inset
    zm = (z1 + z0) / 2
    y0, y1 = y0 + inset, y1 - inset
    out = []
    for k in range(steps + 1):
        a = math.pi / 2 + math.pi * k / steps
        out.append((y1 - half + half * -math.cos(a), zm + half * math.sin(a)))
    for k in range(steps + 1):
        a = -math.pi / 2 + math.pi * k / steps
        out.append((y0 + half + half * -math.cos(a), zm + half * math.sin(a)))
    return out


def pressed_channel(bm, side, half, y0, y1, z0, z1, depth, wall, lip_r, steps=8):
    """Cutter for the round-ended channel pressed along a receiver's side at x = half;
    depth is (at the top, at the bottom)."""
    top, bottom = depth

    def floor(z):
        return bottom + (top - bottom) * (z - z0) / (z1 - z0)
    rings = [[(side * (half - floor(z)), y, z)
              for y, z in _stadium(y0, y1, z0, z1, wall, steps)]]
    for t in (90, 55, 20):
        a = math.radians(t)
        inset, d = lip_r * (math.sin(a) - 1), lip_r * (1 - math.cos(a))
        rings.append([(side * (half - d), y, z)
                      for y, z in _stadium(y0, y1, z0, z1, inset, steps)])
    rings.append([(side * (half + mm(3)), y, z) for _, y, z in rings[-1]])
    mesh.loft(bm, rings if side > 0 else rings[::-1])


def pin_head(bm, side, surface, y, z, r=mm(3.8), proud=mm(1.5), segs=8):
    mesh.lathe(bm, [(0, 0), (0, r), (proud + mm(0.3), r), (proud + mm(0.3), 0)],
               (side * (surface - mm(0.3)), y, z), (side, 0, 0), segs)


def _bump(s, centre, half):
    return max(0.0, math.cos(math.pi / 2 * min(1.0, abs(s - centre) / half))) ** 2


class Grip:
    """The finger-grooved pistol grip, lofted down a front and a back strap: lines of (y, z)
    from the housing to the heel. s runs from 0 at the housing to 1 at the heel, which is
    closed by the foot's rings, each (inset, drop)."""

    def __init__(self, front, back, half, grooves=(0.24, 0.92), groove_depth=mm(2.2),
                 swell=mm(2.5), flare=mm(2.5), ring=20,
                 foot=((mm(1.6), mm(1.4)),)):
        self.front, self.back, self.half = front, back, half
        self.grooves, self.groove_depth = grooves, groove_depth
        self.swell, self.flare, self.count = swell, flare, ring
        self.foot = foot

    @staticmethod
    def strap(line, s):
        pts = [Vector(p) for p in mesh.fillet(line, STRAP_FILLET, closed=False)]
        seg = [(b - a).length for a, b in zip(pts, pts[1:])]
        d = s * sum(seg)
        for a, b, length in zip(pts, pts[1:], seg):
            if d <= length or b is pts[-1]:
                return a.lerp(b, min(1.0, d / length))
            d -= length
        return pts[-1]

    def station(self, s, inset=0.0):
        front, back = self.strap(self.front, s), self.strap(self.back, s)
        d = (back - front).normalized()
        g0, g1 = self.grooves
        if g0 < s < g1:
            front = front + d * self.groove_depth * \
                math.sin(3 * math.pi * (s - g0) / (g1 - g0)) ** 2
        flare = self.flare * max(0.0, (s - 0.86) / 0.14) ** 1.5
        swell = self.swell * 0.6 * _bump(s, 0.45, 0.4)
        front, back = front - d * (flare - inset), back + d * (flare + swell - inset)
        return front, back, flare - inset

    def ring(self, s, inset=0.0):
        front, back, grow = self.station(s, inset)
        d = back - front
        t = min(1.0, max(0.0, s) / 0.25)
        n = 2.6 + 2.4 * (1 - t)
        egg = t * 0.16
        pts = []
        for k in range(self.count):
            a = 2 * math.pi * k / self.count
            c, sn = math.cos(a), math.sin(a)
            u = 0.5 * (1 - math.copysign(abs(c) ** (2 / n), c))
            w = self.half + mm(0.6) * min(1.0, max(0.0, s) / 0.5) + grow
            w *= 1 - egg + 2 * egg * u
            w += self.swell * _bump(s, 0.45, 0.4) * u ** 2
            x = math.copysign(abs(sn) ** (2 / n), sn) * w
            y, z = front + d * u
            pts.append((x, y, z))
        return pts

    def heel(self):
        return self.station(1.0)[:2]

    def build(self, bm, lead=None):
        """lead: the rings above s = 0, given by a gun whose grip shows beside its housing;
        without it the top is a ring hidden inside the housing."""
        g0, g1 = self.grooves
        stations = [0.0, 0.025, 0.05, 0.08, 0.11, 0.15] + \
            [g0 + (g1 - g0) * k / 12 for k in range(13)] + [0.95, 1.0]
        if lead is None:
            lead = [[(x, y, z + mm(2.5)) for x, y, z in self.ring(0.0, inset=mm(1.5))]]
        rings = lead + [self.ring(s) for s in stations]
        front, back = self.heel()
        d = (back - front).normalized()
        drop = Vector((d.y, -d.x)) if -d.x < 0 else Vector((-d.y, d.x))
        for inset, down in self.foot:
            rings.append([(x, y + drop.x * down, z + drop.y * down)
                          for x, y, z in self.ring(1.0, inset=inset)])
        mesh.loft(bm, rings)
