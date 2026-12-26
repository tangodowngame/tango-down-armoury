"""The walnut target grips: two halves that meet in front of the tang and behind its lower part, and leave
the top of the backstrap bare. Each is drawn as slices from the front of the hand to the back."""
from mathutils import Vector

from weapon_kit import mesh, scene
from weapon_kit.pistol import TURNED, controls, fine_cut
from weapon_kit.pistol.curve import curve
from weapon_kit.revolver import outward, polish

from . import frame, receiver, shading
from .frame import FRAME_HALF, MM, P, ellipse, made, mm

GAP = 0.04  # between the halves
OUT = FRAME_HALF + 0.06
# slices up the grip: front column and row, back column and row, then in mm: half width at the front edge and how
# far its rounding reaches, half width where that ends, in the middle and where the back's rounding starts, how far
# the back's reaches, and half width at the back edge
BUTT = ((529.0, 403.6, 693.0, 404.4, GAP, 7.2, 14.3, 15.9, 14.4, 6.6, GAP), (526.4, 402.4, 695.2, 402.6, GAP, 7.6, 15.0, 16.7, 15.2, 7.0, GAP), (525.0, 400.0, 695.9, 399.6, GAP, 8.0, 15.4, 17.2, 15.6, 7.2, GAP))
SLICES = ((524.9, 394, 695.0, 392.5, GAP, 8.2, 15.4, 17.3, 15.6, 7.4, GAP), (528.0, 372, 690.4, 370, GAP, 8.4, 15.0, 17.0, 15.2, 7.6, GAP), (532.0, 345, 683.0, 343, GAP, 8.4, 14.6, 16.6, 14.8, 7.8, GAP),
          (535.2, 315, 675.0, 314, GAP, 8.4, 14.2, 16.2, 14.4, 8.0, GAP), (536.6, 289, 666.4, 286, GAP, 8.2, 13.9, 15.9, 14.1, 8.0, GAP), (534.2, 267, 657.0, 262, GAP, 7.8, 13.7, 15.7, 13.8, 7.8, GAP),
          (527.0, 251, 646.8, 240, GAP, 7.2, 13.5, 15.5, 13.6, 7.4, GAP), (516.0, 241.4, 636.0, 220, GAP, 6.6, 13.3, 15.3, 13.4, 6.8, GAP), (503.6, 235.6, 624.6, 200.6, GAP, 6.0, 13.0, 15.0, 13.1, 6.2, GAP),
          (491.0, 233.6, 614.0, 185, GAP, 5.4, 12.6, 14.7, 12.7, 5.6, GAP), (479.0, 235.4, 604.6, 172, 0.6, 4.8, 12.2, 14.4, 12.2, 4.8, 2.6), (468.6, 238.8, 597.2, 162.6, 2.4, 4.0, 11.8, 14.2, 11.6, 4.0, 5.2),
          (462.2, 236.6, 591.6, 155.6, 4.4, 3.2, 11.3, 14.0, 11.0, 3.2, OUT), (459.2, 226, 586.6, 149.6, 5.8, 2.6, 10.8, 13.8, 10.6, 2.6, OUT), (459.0, 212, 582.2, 144, 6.8, 2.2, 10.4, 13.6, 10.3, 2.2, OUT),
          (461.2, 194, 577.4, 136.6, OUT, 2.0, 10.1, 13.3, 10.1, 2.0, OUT), (466.4, 174, 573.0, 129, OUT, 1.9, 9.9, 12.9, 9.9, 1.9, OUT), (475.4, 154, 569.4, 122.4, OUT, 1.8, 9.7, 12.3, 9.7, 1.8, OUT),
          (488.6, 137.0, 566.0, 117.2, OUT, 1.7, 9.5, 11.5, 9.5, 1.7, OUT), (504.4, 123.8, 562.6, 113.6, OUT, 1.6, 9.3, 10.6, 9.4, 1.6, OUT))
CROWN = ((519.0, 116.0, 559.8, 111.6, OUT, 1.4, 9.2, 9.8, 9.2, 1.3, OUT), (528.0, 112.6, 557.6, 110.6, OUT, 1.0, 8.9, 9.1, 8.9, 1.0, OUT), (535.0, 111.0, 555.4, 110.2, OUT, 0.5, 8.0, 8.1, 8.0, 0.5, OUT))
FRONT_STEPS, BACK_STEPS, ACROSS = 4, 3, 4

MEDAL, MEDAL_R = (548.0, 185.6), 6.1
SCREW, SCREW_R = (594.4, 262.6), 2.75


def slices():
    along = curve([BUTT[-1], *SLICES, CROWN[0]], 1.3, 0.0)[1:-1]
    return [*BUTT, *((*s[:4], max(GAP, s[4]), *s[5:-1], max(GAP, s[-1])) for s in along), *CROWN]


def _slice(s):
    """The points of one slice, front edge to back edge, as (x in mm, column, row)."""
    c0, r0, c1, r1, x0, reach0, x1, x2, x3, reach1, x4 = s
    a, b = Vector((c0, r0)), Vector((c1, r1))
    long = (b - a).length / MM
    u = (b - a).normalized() * MM
    out = [(x1 - d, i) for i, d in ellipse(reach0, x1 - x0, FRONT_STEPS)]
    mid, span = 2 * x2 - (x1 + x3) / 2, long - reach0 - reach1
    for k in range(1, ACROSS):
        t = k / ACROSS
        out.append((x1 * (1 - t) ** 2 + 2 * t * (1 - t) * mid + x3 * t * t, reach0 + span * t))
    out += [(x3 - d, long - i) for i, d in reversed(ellipse(reach1, x3 - x4, BACK_STEPS))]
    return [(x, a.x + u.x * i, a.y + u.y * i) for x, i in out]


def height(col, row):
    """How far the wood stands out from the middle of the gun at a point of the picture, in mm."""
    best = min((p for s in slices() for p in _slice(s)), key=lambda p: (p[1] - col) ** 2 + (p[2] - row) ** 2)
    return best[0]


def _half(bm):
    """The left half."""
    rows = [[bm.verts.new((mm(x), *P(c, r))) for x, c, r in _slice(s)] for s in slices()]
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a) - 1):
            mesh._face(bm, (a[i], a[i + 1], b[i + 1], b[i]))
    rim = [*rows[0], *(r[-1] for r in rows[1:-1]), *reversed(rows[-1]), *(r[0] for r in reversed(rows[1:-1]))]
    back = [bm.verts.new((mm(GAP / 2), v.co.y, v.co.z)) for v in rim]
    # the ends of the two slices, then the walls that stand off the middle, then the flat back
    n = len(rows[0])
    inner = [back[0], back[n - 1]]
    mesh._face(bm, [*rows[0], inner[1], inner[0]])
    m = n + len(rows) - 2
    mesh._face(bm, [*reversed(rows[-1]), back[m + n - 1], back[m]])
    for i in [*range(n - 1, m), *range(m + n - 1, len(rim))]:
        j = (i + 1) % len(rim)
        mesh._face(bm, (rim[i], rim[j], back[j], back[i]))
    flat = [back[0], *back[n - 1:m + 1], *back[m + n - 1:]]
    mesh._face(bm, flat)
    used = {v for f in bm.faces for v in f.verts}
    for v in back:
        if v not in used:
            bm.verts.remove(v)


def _tang(bm):
    """The room for the frame, which the halves close round."""
    points = [*curve(receiver.BACK, 0.3)[1:], (592, 158), (606, 184), (626, 226), (637, 262), (645, 300), (650, 328), (546, 328), (548, 296), (545, 262), (537, 234), (523, 212), (506, 200), (489, 196), (474, 199), (464, 206.4), (455, 209), (440, 196), (436, 186), (420, 100), (440, 60)]
    line = [P(*p[:2]) for p in points]
    mesh.prism(bm, line, -mm(OUT), mm(OUT))


def _holes(bm):
    for (c, r), wide, deep in ((MEDAL, MEDAL_R + 0.12, 2.4), (SCREW, SCREW_R + 0.25, 3.2)):
        x = height(c, r)
        mesh.cylinder(bm, (mm(x - deep), *P(c, r)), (mm(x + 3), *P(c, r)), mm(wide), 22 if wide > 4 else 14)


def mirrored(part):
    """The same part on the other side of the gun."""
    def build(bm):
        x, y, z = scene.world(part)
        verts = [bm.verts.new((-v.co.x - x, v.co.y + y, v.co.z + z)) for v in part.data.vertices]
        for p in part.data.polygons:
            mesh._face(bm, [verts[i] for i in reversed(p.vertices)])
    return build


def _medal(side):
    def build(bm):
        x = height(*MEDAL)
        line = [(1.0, MEDAL_R), (2.25, MEDAL_R), (2.5, MEDAL_R - 0.35), (2.6, 0.0)]
        mesh.lathe(bm, [(mm(t), mm(r)) for t, r in line], (side * mm(x - 2.4), *P(*MEDAL)), (side, 0, 0), 18)
    return build


def _screw(bm):
    x = height(*SCREW)
    controls.slotted_screw(bm, P(*SCREW), 1, mm(x - 3.1), mm(x - 0.9), mm(SCREW_R), -30.0, mm(0.8), 8)
    # the nut the screw runs into, on the right
    mesh.lathe(bm, [(0.0, mm(SCREW_R)), (mm(2.1), mm(SCREW_R)), (mm(2.3), mm(SCREW_R - 0.25)), (mm(2.3), 0.0)], (-mm(x - 3.1), *P(*SCREW)), (-1, 0, 0), 12)


def build():
    left = made("GripLeft", _half, shading.WOOD, 0.2, angle=TURNED, segments=1)
    for cut in (_tang, _holes):
        fine_cut(outward(left), cut)
    polish(left, 40)
    polish(made("GripRight", mirrored(left), shading.WOOD, 0.2, angle=TURNED, segments=1), 40)
    made("Medallions", lambda bm: [_medal(s)(bm) for s in (1, -1)], shading.GOLD, 0.2, angle=TURNED, segments=1)
    polish(made("GripScrew", _screw, shading.SCREW, 0.2, angle=TURNED, segments=1), 33)
