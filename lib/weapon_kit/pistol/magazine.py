"""A raked double-stack box magazine."""
import math

from .. import mesh
from ..mesh import mm_ as mm
from . import plan, round9


class Column:
    """The box a magazine fills: front and back at height z0, leaning forward by `lean` degrees
    as it rises."""

    def __init__(self, y_front, y_back, z0, lean):
        self.y_front, self.y_back, self.z0 = y_front, y_back, z0
        self.slope = math.tan(math.radians(lean))

    def front(self, z):
        return self.y_front - (z - self.z0) * self.slope

    def back(self, z):
        return self.y_back - (z - self.z0) * self.slope


def body(bm, column, stations, corner=3):
    """stations, from the floor up: (z, half width, front inset, back inset, front radius, back
    radius)."""
    mesh.loft(bm, [plan(column.front(z) + front, column.back(z) - back, half, rf, rb, z, corner)
                   for z, half, front, back, rf, rb in stations])


def well(bm, column, z0, z1, half, gap, r_front, r_back):
    """Cutter for the well: the column with `gap` round it. Open at both ends."""
    body(bm, column, [(z, half, -gap, -gap, r_front, r_back) for z in (z0, z1)], corner=3)


def mouth(bm, column, z_top, depth, half, wall=mm(1.0)):
    """Cutter for the room between the lips."""
    y0, y1 = column.front(z_top) + wall, column.back(z_top) - wall
    mesh.box(bm, (-half, y0, z_top - depth), (half, y1, z_top + mm(5)))


def throat(bm, column, z_top, drop, lip):
    """Cutter that takes the front wall down by `drop`, so that the top round's nose stands
    clear. The lips reach `lip` forward from the back."""
    y0, y1 = column.front(z_top) - mm(9), column.back(z_top) - lip
    mesh.prism(bm, [(y1, z_top + mm(5)), (y0, z_top + mm(5)), (y0, z_top - drop),
                    (y1 - drop * 0.6, z_top - drop)], -mm(20), mm(20))


def rounds(bm, column, z, count=2, rise=3.0, offset=mm(3.2), drop=mm(9.5), case=0, bullet=1,
           back=mm(1.9), segs=12, cartridge=round9.build):
    """The top round, centred at height z, and the staggered ones below it (in one line with an
    offset of 0). `cartridge` builds a round and takes what round9.build does."""
    for i in range(count):
        x = 0.0 if i == 0 else offset * (1 if i % 2 else -1)
        h = z - i * drop
        cartridge(bm, (x, column.back(h) - back, h), rise, case, bullet, segs)


def floorplate(bm, y_front, y_back, half, top, bottom, r_front, r_back, edge=mm(1.0), corner=5):
    """top and bottom are heights as functions of y, so that a plate can thicken to the front."""
    def ring(inset, z):
        return plan(y_front + inset, y_back - inset, half - inset, max(r_front - inset, mm(0.3)),
                    max(r_back - inset, mm(0.3)), z, corner)
    mesh.loft(bm, [ring(0.0, top), ring(0.0, lambda y: bottom(y) + edge),
                   ring(edge * 0.3, lambda y: bottom(y) + edge * 0.3), ring(edge, bottom)])
