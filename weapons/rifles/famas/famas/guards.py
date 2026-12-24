"""The F1's pressed-strap trigger guard, and the G1 and G2's that takes a whole gloved hand."""
import math

from weapon_kit import mesh

from . import frame, shading
from .frame import P, made, mm, pts

STRAP = ((1112, 364, 0), (1111, 374, 2.5), (1124.5, 397, 9), (1124, 432, 13), (1088, 459, 14),
         (1000, 445.5, 12), (962, 436, 12), (962, 398, 9), (973, 384, 4), (969, 374.5, 2),
         (950, 375, 0))
G2_LINE = ((1212, 336, 0), (1198, 366, 8), (1092, 565, 14), (985, 610, 30), (900, 623.5, 40),
           (845, 625, 30), (800, 611, 0))
G2_WIDTH = (34, 26, 22, 18, 15, 14, 8)  # how thick the bar is at each point, in picture pixels


def _line(line, segs):
    return mesh.fillet(pts(*line), 0.0, segs=segs, closed=False)


def _strap(bm):
    mesh.slab(bm, mesh.strip(_line(STRAP, 5), mm(1.9)), -mm(5.5), mm(5.5), mm(0.5), steps=1)
    mesh.slab(bm, pts((1106, 359), (1162, 359), (1162, 365.5), (1106, 365.5)), -mm(7), mm(7), mm(0.4),
              steps=1)
    for (c0, c1), (r0, r1) in (((1123, 1147), (363.2, 375.5)), ((956, 976), (356, 371))):
        y = P((c0 + c1) / 2, 0)[0]
        z0, z1 = P(0, r1)[1], P(0, r0)[1]
        mesh.cylinder(bm, (0, y, z0), (0, y, z1), frame.px((c1 - c0) / 2), 6)


def _g2(bm):
    line = _line(G2_LINE, 4)
    ends = [P(c, r) for c, r, _ in G2_LINE]

    def width(p):
        """The bar's thickness at a point on the line, from the nearest two of its corners."""
        near = sorted(range(len(ends)), key=lambda i: _far(p, ends[i]))[:2]
        a, b = (_far(p, ends[i]) for i in near)
        t = a / (a + b) if a + b else 0.0
        return frame.px(G2_WIDTH[near[0]] * (1 - t) + G2_WIDTH[near[1]] * t)
    # lofted along the bar, so each side is a run of quads and not one long curved face
    outline = mesh.strip(line, [width(p) for p in line])
    mesh.loft(bm, [_section(outline[i], outline[-1 - i]) for i in range(len(line))])


def _section(a, b, half=mm(9.0), r=mm(1.8), steps=2):
    """The bar's rounded cross section between two (y, z) points on its edges."""
    across = _far(a, b)
    r = min(r, across * 0.4)
    ring = []
    for sx, sv, start in ((1, 0, 270), (1, 1, 0), (-1, 1, 90), (-1, 0, 180)):
        for k in range(steps + 1):
            t = math.radians(start + 90 * k / steps)
            x = sx * (half - r) + r * math.cos(t)
            v = ((across - r if sv else r) + r * math.sin(t)) / across
            ring.append((x, a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v))
    return ring


def _far(p, q):
    return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5


def build():
    made.into(frame.GUARD)("GuardF1", _strap, shading.STEEL, 0.2, segments=1)
    made.into(frame.GUARD_G2)("GuardG2", _g2, shading.POLYMER, 0.3, segments=1)
