"""A fluted cylinder, its chambers and its ejector."""
import math

import bmesh

from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import crease

BACK = (0, 1, 0)


def outward(ob):
    """Turns a part's faces to look outwards, which in so hollow a shape as a grip they may not."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    inside_out = bm.calc_volume(signed=True) < 0
    bm.free()
    if inside_out:
        ob.data.flip_normals()
    return ob


def polish(ob, angle=32.0, flat=0.15):
    """Smooth faces with hard edges only where they meet at `angle` degrees or more. `fine_cut` leaves the
    walls of its cuts flat shaded, which a flute or a chamber must not be. Faces that lie in one plane to
    within `flat` degrees are joined first."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.02), edges=bm.edges)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(flat), verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    return crease(ob, angle)


class Cylinder:
    """`front` and `rear` are its two faces and `z` its axis, in the middle plane of the gun. `pitch` is the
    circle the chambers lie on. The first chamber stands straight above the axis, in line with the bore, so
    the gun fires a chamber at every 360 / count degrees. With a `throat` a chamber narrows to that radius
    in front of the `case`; without one it is a plain hole. Sizes in metres."""

    def __init__(self, front, rear, z, r, pitch, count=6, chamber=mm(4.95), throat=None, case=mm(33.4)):
        self.front, self.rear, self.z, self.r, self.pitch, self.count = front, rear, z, r, pitch, count
        self.chamber, self.throat, self.case = chamber, throat, case

    @property
    def step(self):
        return 360.0 / self.count

    def angle(self, k):
        """Where chamber k lies, in degrees from the left side upwards."""
        return 90.0 - k * self.step

    def polar(self, degrees, r):
        a = math.radians(degrees)
        return r * math.cos(a), self.z + r * math.sin(a)

    def at(self, k, y):
        """The middle of chamber k."""
        x, z = self.polar(self.angle(k), self.pitch)
        return x, y, z

    def body(self, chamfer=mm(0.7), back=mm(0.35), segs=72):
        long = self.rear - self.front

        def build(bm):
            mesh.lathe(bm, [(0.0, self.r - chamfer), (chamfer, self.r), (long - back, self.r), (long, self.r - back)],
                       (0.0, self.front, self.z), BACK, segs)
        return build

    def chambers(self, segs=14):
        def build(bm):
            for k in range(self.count):
                x, _, z = self.at(k, 0.0)
                line = [(-mm(1), self.chamber), (self.rear - self.front + mm(1), self.chamber)]
                if self.throat:
                    foot = self.rear - self.case - self.front
                    line[:1] = [(-mm(1), self.throat), (foot - mm(0.3), self.throat), (foot, self.chamber)]
                mesh.lathe(bm, line, (x, self.front, z), BACK, segs)
        return build

    def flutes(self, end, half, depth, runout, segs=30, steps=4):
        """Cutters for the flutes, between the chambers: `half` their width at the surface over two, `depth`
        how deep they go, `end` where their rounded ends stop and `runout` how far those ends reach."""
        rise = self.r - math.sqrt(self.r ** 2 - half ** 2)
        lift = depth - rise
        cut = (half ** 2 + lift ** 2) / (2 * lift)  # the radius of the tool
        middle = self.r - depth + cut
        long = runout / math.sqrt(1 - ((cut - depth) / cut) ** 2)

        def build(bm):
            for k in range(self.count):
                x, z = self.polar(self.angle(k) - self.step / 2, middle)
                line = [(-mm(1), cut), (end - runout - self.front, cut)]
                for j in range(1, steps + 1):
                    t = runout * j / steps
                    line.append((end - runout - self.front + t, cut * math.sqrt(1 - (t / long) ** 2)))
                line += [(line[-1][0] + mm(0.6), cut * 0.5)]
                mesh.lathe(bm, line, (x, self.front, z), BACK, segs)
        return build

    def notches(self, y0, y1, turn, half=3.4, depth=mm(1.1)):
        """Cutters for the stop notches, `turn` degrees on from each chamber and `half` degrees wide each way."""
        def build(bm):
            for k in range(self.count):
                mid = self.angle(k) + turn
                rings = []
                for a in (mid - half, mid + half):
                    lo, hi = self.polar(a, self.r - depth), self.polar(a, self.r + mm(1))
                    rings.append([(lo[0], y0, lo[1]), (lo[0], y1, lo[1]), (hi[0], y1, hi[1]), (hi[0], y0, hi[1])])
                mesh.loft(bm, rings)
        return build

    def leads(self, y0, y1, turn, sweep=32.0, half=3.4, depth=mm(0.6), steps=4):
        """Cutters for the shallow ramps that lead the stop into its notches, narrowing as they run out."""
        def build(bm):
            for k in range(self.count):
                start = self.angle(k) + turn + half - 0.6
                rings = []
                for j in range(steps + 1):
                    t = j / steps
                    a, w = start + sweep * t, (y1 - y0) / 2 * (1 - 0.72 * t * t)
                    y = (y0 + y1) / 2
                    lo, hi = self.polar(a, self.r - depth * (1 - t) + mm(0.1) * t), self.polar(a, self.r + mm(1))
                    rings.append([(lo[0], y - w, lo[1]), (lo[0], y + w, lo[1]), (hi[0], y + w, hi[1]), (hi[0], y - w, hi[1])])
                mesh.loft(bm, rings)
        return build

    def recess(self, r, deep, hole, segs=36):
        """Cutters for the seat of the ejector's star and the hole its rod runs in, as two separate cuts."""
        def seat(bm):
            mesh.lathe(bm, [(0.0, r), (deep + mm(1), r)], (0.0, self.rear - deep, self.z), BACK, segs)

        def bore(bm):
            mesh.lathe(bm, [(0.0, hole), (self.rear - self.front + mm(2), hole)], (0.0, self.front - mm(1), self.z), BACK, 12)
        return seat, bore

    def star(self, r, deep, gap=mm(0.1), bend=5):
        """The ejector's star: a disc cut away round the chambers, flush with the cylinder's rear face."""
        cut = self.chamber + gap
        reach = math.degrees(math.acos((self.pitch ** 2 + r ** 2 - cut ** 2) / (2 * self.pitch * r)))

        def build(bm):
            ring = []
            for k in range(self.count):
                c = self.angle(-k)
                x, z = self.polar(c, self.pitch)
                a, b = self.polar(c - reach, r), self.polar(c + reach, r)
                a0, a1 = (math.atan2(p[1] - z, p[0] - x) for p in (a, b))
                inward = math.radians(c + 180)
                a0, a1 = (inward + math.remainder(v - inward, 2 * math.pi) for v in (a0, a1))
                ring += [(x + cut * math.cos(a0 + (a1 - a0) * j / bend), z + cut * math.sin(a0 + (a1 - a0) * j / bend))
                         for j in range(bend + 1)]
                ring.append(self.polar(c + self.step / 2, r))
            mesh.extrude_y(bm, ring, self.rear - deep, self.rear)
        return build

    def ratchet(self, r, high, bite=0.76):
        """The teeth in the middle of the star that the hand turns the cylinder by."""
        def build(bm):
            ring = []
            for k in range(self.count):
                a = self.angle(-k)
                ring += [self.polar(a, r), self.polar(a + self.step * 0.86, r * bite)]
            mesh.extrude_y(bm, ring, self.rear - mm(1.2), self.rear + high)
        return build

    def rod(self, line, segs=14):
        """The ejector's rod, as (y, radius) points from the front."""
        def build(bm):
            mesh.lathe(bm, [(y - line[0][0], r) for y, r in line], (0.0, line[0][0], self.z), BACK, segs)
        return build
