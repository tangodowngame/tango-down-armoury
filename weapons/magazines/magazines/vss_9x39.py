"""The plastic 9x39 magazine of the AS Val and the VSS Vintorez, with ribs like two combs pushed
together on each side.

`MAG20` is the Val's and `MAG10` the VSS's, in blacker plastic. A magazine of another length is a
`Magazine` with other arguments, a line in `texture.SETS`, a finish's `rub` in `shading.PROPERTIES`,
and a set of its own to bake.

Origin: the back edge where it leaves the well; the front looks along -Y.
"""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part, world
from weapon_kit.settle import settle

from . import round939

mm = mesh.mm_

HALF, IN_WELL = 13.5, 13.4  # mm; its width is judged from what two columns of rims need
DEPTH, WELL_DEPTH = 69.0, 60.4  # the front stands out below the well
PANEL = 1.25  # how far the sides are sunk between the ribs
# the shoulder follows the well's sloping mouth, `SLANT` mm down for each mm forward
SLANT = -0.117
SHOULDER = (0.7, 1.7)
PITCH = 12.05
REAR_RIB, FRONT_RIB = (7.6, 42.6), (25.8, 57.2)
RIB_WIDTH = 1.5
TOP = -45.4
ROUND_AT = (3.2, -40.4)  # the top round's head from the back edge, and its axis from the origin
WALL = 1.5


class Magazine:
    """`foot` is its length below the well and `radius` its back edge's bend, in mm; `tilt` is in
    degrees from upright. `front_ribs` and `rear_ribs` are (the first one's place, how many)."""

    def __init__(self, set_name, collection, prefix, rounds, foot, front_ribs, rear_ribs, tilt=11.0, radius=780.0,
                 plastic="VssPlastic"):
        self.set_name, self.collection, self.prefix = set_name, collection, prefix
        self.rounds, self.foot = rounds, foot
        self.front_ribs, self.rear_ribs = front_ribs, rear_ribs
        self.tilt, self.radius = math.radians(tilt), radius
        self.plastic = plastic

    def at(self, s, d):
        """(y, z) of the point s mm down the back edge from the well and d mm ahead of it."""
        a = self.tilt + max(0.0, s) / self.radius
        down, ahead = Vector((-math.sin(a), -math.cos(a))), Vector((-math.cos(a), math.sin(a)))
        if s <= 0:
            return (down * s + ahead * d) * mm(1)
        first = Vector((-math.cos(self.tilt), math.sin(self.tilt)))
        return ((first - ahead) * self.radius + ahead * d) * mm(1)

    @staticmethod
    def _side(half, depth, sunk):
        """Half the section from back to front: (half width, distance from the back edge)."""
        p = half - PANEL * sunk
        line = [(half - 3.4, 0.0), (half - 1.2, 0.7), (half - 0.2, 2.2), (half, 3.8), (half, 5.4), (p, 6.4)]
        line += [(p, depth * 0.40), (p, depth - 17.4), (p - 0.45 * sunk, depth - 16.8), (p - 0.45 * sunk, depth - 16.2),
                 (p, depth - 15.6)]
        return line + [(p, depth - 4.0), (p - 0.5, depth - 1.7), (p - 1.9, depth - 0.45), (p - 4.0, depth)]

    def _ring(self, s, half, depth, sunk, slant=0.0, back=0.0):
        side = [(mm(x), *self.at(s + slant * d, d + back * max(0.0, 1 - d / 8))) for x, d in self._side(half, depth, sunk)]
        return side + [(-x, y, z) for x, y, z in reversed(side)]

    def _body(self, bm):
        h, d = HALF, DEPTH
        a, b = SHOULDER
        rings = [self._ring(TOP + 2.0, IN_WELL - 0.6, WELL_DEPTH, 0, 0.06), self._ring(TOP + 2.8, IN_WELL, WELL_DEPTH, 0, 0.06),
                 self._ring(a, IN_WELL, WELL_DEPTH, 0, SLANT), self._ring(a + 0.2, h - 0.4, d - 2.0, 0, SLANT),
                 self._ring(b - 0.2, h, d - 1.2, 0, SLANT), self._ring(b + 0.8, h, d - 0.3, 0, SLANT),
                 self._ring(b + 2.2, h, d, 1, SLANT)]
        end = self.foot - 18.5
        n = max(2, round((end - b) / 12))
        rings += [self._ring(b + 2.2 + (end - b - 2.2) * i / n, h, d, 1, SLANT * max(0.0, 1 - 1.6 * i / n))
                  for i in range(1, n + 1)]
        f = self.foot
        rings += [self._ring(f - 14.6, h, d, 0), self._ring(f - 8.0, h, d + 0.2, 0),
                  self._ring(f - 7.5, h - 0.6, d - 0.5, 0, back=0.5), self._ring(f - 6.9, h - 0.6, d - 0.5, 0, back=0.5),
                  self._ring(f - 6.4, h + 0.2, d + 0.8, 0), self._ring(f - 0.8, h + 0.2, d + 1.0, 0),
                  self._ring(f, h - 0.7, d + 0.2, 0, back=0.7)]
        mesh.loft(bm, rings)
        for (first, count), (d0, d1) in ((self.front_ribs, FRONT_RIB), (self.rear_ribs, REAR_RIB)):
            for k in range(count):
                for side in (1, -1):
                    self._rib(bm, side, first + PITCH * k, d0, d1)
        self._lips(bm)

    def _rib(self, bm, side, s, d0, d1):
        """A thin ridge from the panel's level up to the sides'."""
        w = RIB_WIDTH / 2
        low, top = HALF - PANEL - 0.5, HALF - 0.05
        rings = []
        for d, end in ((d0 - 0.7, 0), (d0 + 0.5, 1), (d1 - 0.5, 1), (d1 + 0.7, 0)):
            high = top if end else HALF - PANEL - 0.2
            rings.append([(side * mm(x), *self.at(s + o, d)) for x, o in
                          ((low, -w), (high, -w * 0.62), (high, w * 0.62), (low, w))])
        mesh.loft(bm, rings)

    def _lips(self, bm):
        line = [(*self.at(TOP + 5, 1.6), 0.0), (*self.at(TOP, 1.6), mm(1.6)), (*self.at(TOP, 34), mm(4)),
                (*self.at(TOP + 5, 41), 0.0)]
        for side in (1, -1):
            mesh.slab(bm, line, *sorted((side * mm(5.0), side * mm(IN_WELL - 0.9))), mm(1.5), steps=2)

    def _hollow(self, bm):
        """Opens the top so that the rounds stand in it."""
        w = mm(IN_WELL - WALL)
        corners = [self.at(s, d) for s, d in ((TOP - 6, 2.4), (TOP - 6, WELL_DEPTH - 1.2), (-26, WELL_DEPTH - 1.2), (-26, 2.4))]
        mesh.prism(bm, [tuple(p) for p in corners], -w, w)

    def _rounds(self, bm):
        d, s = ROUND_AT
        ahead = Vector((0.0, *(self.at(s, 1) - self.at(s, 0))))
        r = round939.RIM / 2
        x = mm(3.4)
        beside = -(mm(IN_WELL - WALL) - r - mm(0.1))
        drop = math.sqrt((2 * r) ** 2 - (x - beside) ** 2) / mm(1)
        for px, down, sides in ((x, 0.0, 14), (beside, drop, 12)):
            round939.build(bm, (px, *self.at(s + down, d)), ahead, (0, 0, 1), 0, 1, sides=sides)
        # what is under them is dark
        w = mm(IN_WELL - WALL - 0.3)
        with mesh.material(2):
            corners = [self.at(k, e) for k, e in ((-28.4, 2.8), (-28.4, WELL_DEPTH - 1.6), (-25, WELL_DEPTH - 1.6), (-25, 2.8))]
            mesh.prism(bm, [tuple(p) for p in corners], -w, w)

    def place(self, collection, origin, mat):
        """`mat` gives a finish's material by name; returns the body, whose origin is the magazine's."""
        import bmesh

        def capped(bm):
            self._rounds(bm)
            bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=20)
        name = "%s_Mag%d" % (self.prefix, self.rounds)
        body = part(name, collection, self._body, mat(self.plastic))
        finish(body, mm(0.2), segments=1, angle=179, cut=self._hollow)
        settle(body, mm(0.06), 32)
        part(self.prefix + "_Rounds", collection, capped, [mat("SteelCase"), mat("Copper"), mat(self.plastic)], parent=body)
        here = world(body)
        body.location = tuple(body.location[i] + origin[i] - here[i] for i in range(3))
        return body


MAG20 = Magazine("Vss939Mag20", "Mag_AsVal20", "VSSMAG20", 20, 119.5, front_ribs=(4.6, 9), rear_ribs=(10.2, 8))
MAG10 = Magazine("Vss939Mag10", "Mag_Vss10", "VSSMAG10", 10, 61.5, front_ribs=(8.6, 3), rear_ribs=(7.0, 3), radius=3000.0,
                 plastic="VssBlack")
