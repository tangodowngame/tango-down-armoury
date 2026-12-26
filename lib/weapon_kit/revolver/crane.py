"""The hinge a cylinder swings out on. The crane is the left front of the frame: an arm that carries the
cylinder's axis and turns on a hub low in the frame."""
import math

from .. import mesh
from ..mesh import mm_ as mm


class Hinge:
    """`x` and `z` are the hub's middle and `hub` its radius. The cylinder has to pass the frame's lower left
    edge on its way out, so nothing of the frame beside the cylinder may stand further than `clear` from
    the hub's middle on that side."""

    def __init__(self, cylinder, x, z, hub, gap=mm(0.12)):
        self.cylinder, self.x, self.z, self.hub, self.gap = cylinder, x, z, hub, gap
        self.arm = math.hypot(x, cylinder.z - z)
        self.clear = self.arm - cylinder.r - gap

    def round_edge(self, y0, y1, steps=6):
        """Cutter that takes the frame's edge under the cylinder back to `clear`, the same on both sides."""
        def build(bm):
            arc = [(self.clear * math.cos(a), self.clear * math.sin(a))
                   for a in (math.radians(2 + 88 * k / steps) for k in range(steps + 1))]
            ring = [(self.x + x, self.z + z) for x, z in arc] + [(self.x, self.z + mm(12)), (self.x + mm(12), self.z + mm(12)),
                                                                (self.x + mm(12), self.z + arc[0][1])]
            for s in (1, -1):
                mesh.extrude_y(bm, [(s * x, z) for x, z in ring], y0, y1)
        return build

    def section(self, contour, inner, top, foot, slack=0.0, steps=12):
        """The arm in section, as (x, z) points. `contour` is the frame's left side over the arm, from the
        top down to where it meets the hub, `inner` the x of the arm's inner face, `top` the radius from the
        hub of its upper edge and `foot` how high its underside is above the hub's middle. With `slack` it
        is the room the frame leaves for it, open to the left."""
        def on(r, a):
            return self.x + r * math.cos(a), self.z + r * math.sin(a)
        high, r, low, side = top + slack, self.hub + slack, foot - slack, inner - slack
        a1 = math.pi - math.acos(min(1.0, (self.x - side) / high))
        first = contour[0][0] if not slack else mm(24)
        a0 = math.acos((first - self.x) / high)
        ring = [on(high, a0 + (a1 - a0) * k / 6) for k in range(7)] + [(side, self.z + low)]
        b0 = math.pi - math.asin(low / r)
        if slack:
            b1 = 1.5 * math.pi
            ring += [on(r, b0 + (b1 - b0) * k / steps) for k in range(steps + 1)] + [(mm(24), self.z - r)]
            return ring
        x, z = contour[-1]
        b1 = 2 * math.pi + math.atan2(z - self.z, x - self.x)
        ring += [on(r, b0 + (b1 - b0) * k / steps) for k in range(steps)]
        return ring + list(reversed(contour[1:]))
