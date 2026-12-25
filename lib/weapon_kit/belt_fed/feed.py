"""The feedway: the tray the belt crosses."""
import math

from .. import mesh
from ..mesh import mm_ as mm


def path(z, x_first, x_lip, r, drop, steps=6):
    """A belt's path: level at height z from x_first to x_lip, over a lip of radius r, then down
    `drop` further."""
    turn = [(x_lip + r * math.sin(a), z - r + r * math.cos(a))
            for a in (math.pi / 2 * k / steps for k in range(steps + 1))]
    return [(x_first, z)] + turn + [(x_lip + r, z - r - drop)]


def tray(bm, y0, y1, z, x_right, x_lip, r, thick, turn=70.0, steps=5):
    """A sheet tray from x_right to the lip at x_lip, where it curls down by `turn` degrees at
    radius r. z is its upper face."""
    def edge(rad):
        a = [math.radians(turn) * k / steps for k in range(steps + 1)]
        return [(x_lip + rad * math.sin(t), z - r + rad * math.cos(t)) for t in a]
    upper, lower = edge(r), edge(r - thick)
    mesh.extrude_y(bm, [(x_right, z)] + upper + lower[::-1] + [(x_right, z - thick)], y0, y1)


def tray_guides(bm, x0, x1, z, height, lines, width=mm(2.0)):
    """Raised ribs across the tray at each y in `lines`, which keep the rounds square to the gun."""
    for y in lines:
        mesh.slab(bm, [(y - width / 2, z - mm(1.0), 0), (y + width / 2, z - mm(1.0), 0),
                       (y + width / 2, z + height, mm(0.6)), (y - width / 2, z + height, mm(0.6))],
                  x0, x1, mm(0.5), steps=1)
