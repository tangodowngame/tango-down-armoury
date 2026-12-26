"""The black plastic grips: upright ribs, and a star in a ring round the stud. The left one is cut away
over the lanyard loop."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut

from . import frame, shading
from .frame import LEAN, MEDAL_R, MM, RELIEF, STAR, STAR_INNER, STAR_R, P, made, mm, right

BACK, CROWN = 10.5, frame.PANEL_OUT
MIDDLE = (1636.0, 848.0)  # a point on the line up the middle, which leans with the handle
HALF = 198.0  # columns from there to the front or the rear edge
EDGE, STEEP = (1.0, 1.5), (1.0, 1.7)

# the right side picture's columns and rows, from the rear of the top forwards and round
TOP = ((109, 150), (122, 144.4), (138, 143.4), (174, 143.4), (190, 144), (203, 148), (212, 156.4), (217.6, 168), (219.6, 181), (218.6, 194))
FRONT = ((207, 253), (193, 322), (181, 380), (172.6, 420), (170.4, 431), (165.6, 438), (156, 440.6))
FOOT = ((110, 440.6), (62, 440.6), (49, 439.4), (41, 435), (37, 427.4), (36.8, 418))
REAR = ((50, 362), (63.8, 300), (77.4, 237), (86, 198), (91, 176), (95.4, 165), (101, 157))
# the left grip's lower corner, over the loop: (column, row, how far its hollow reaches in and drops, in mm)
CUT = ((1740, 1264.6, 1.0, 1.5), (1753, 1259, 1.4, 2.0), (1758, 1246, 2.0, 2.6), (1760, 1222, 3.0, 2.9), (1768, 1195, 3.6, 2.9), (1784, 1172, 3.8, 2.9),
       (1805, 1156, 3.9, 2.9), (1830, 1145, 3.9, 2.8), (1858, 1137, 3.2, 2.4), (1873, 1127, 1.8, 1.9), (1874, 1108, 1.0, 1.5))

RIBS, PITCH, DEEP = 15, 25.2, 0.72  # how many grooves, columns from one to the next, depth in mm
GROOVE_HALF = 0.85  # half its width in mm
GROOVE_ROWS = (370, 1206, 1234)  # their top, and where their floor and their edges end
FIELD_DEEP = 0.5


def across(col, row):
    """How far a point is behind the grip's middle line, in columns."""
    return col - MIDDLE[0] - LEAN * (row - MIDDLE[1])


def crown(col, row):
    """Half the pistol's width over the grips, in mm."""
    return CROWN - 1.5 * min(1.1, (across(col, row) / HALF) ** 2)


def _outline(side):
    def smooth(pts, edge):
        return [(*right(*p), *edge) for p in pts]
    if side > 0:
        rear = [p for p in smooth(REAR, STEEP) if p[1] < 1080]
        return [*smooth(TOP, EDGE), *smooth(FRONT, STEEP), *smooth(FOOT[:1], EDGE), *CUT, *rear]
    return [*smooth(TOP, EDGE), *smooth(FRONT, STEEP), *smooth(FOOT, EDGE), *smooth(REAR, STEEP)]


def _panel(side):
    pts = [(c, r, crown(c, r), reach, min(drop, crown(c, r) - BACK - 0.2)) for c, r, reach, drop in _outline(side)]
    lines = []
    for u in (-135, -70, 0, 70, 135):
        line = []
        for row in (440, 1060 if side > 0 and u > 0 else 1225):
            col = MIDDLE[0] + u + LEAN * (row - MIDDLE[1])
            line.append((col, row, crown(col, row)))
        lines.append(line)
    return lambda bm: RELIEF.one(bm, [RELIEF.edge(pts, 2)], lines, side, BACK)


def _medal_rows(u):
    """The rows where a line up the grip enters and leaves the round field."""
    y, z = STAR
    c0, r0 = frame.MUZZLE_COL + (y - frame.MUZZLE_Y) * 1000 * MM, frame.FRAME.grip_row - z * 1000 * MM
    off = (u - across(c0, r0)) / math.hypot(1, LEAN)
    reach = MEDAL_R * 1000 * MM
    if abs(off) >= reach:
        return None
    half = math.sqrt(reach * reach - off * off) / math.hypot(1, LEAN)
    mid = r0 - LEAN * (u - across(c0, r0)) / (1 + LEAN * LEAN)
    return mid - half, mid + half


def _grooves(bm):
    for side in (1, -1):
        for i in range(RIBS):
            u = (i - (RIBS - 1) / 2) * PITCH
            section = [(u - GROOVE_HALF * MM, 0.12), (u + GROOVE_HALF * MM, 0.12), (u, -DEEP)]

            def ring(rows):
                out = []
                for (v, x), row in zip(section, rows):
                    col = MIDDLE[0] + v + LEAN * (row - MIDDLE[1])
                    out.append((side * mm(crown(col, row) + x), *P(col, row)))
                return out
            top, low, end = GROOVE_ROWS
            foot = ring((end, end, low))
            medal = [_medal_rows(v) for v, _ in section]
            if all(medal):
                mesh.loft(bm, [ring([top] * 3), ring([m[0] for m in medal])])
                mesh.loft(bm, [ring([m[1] for m in medal]), foot])
            else:
                mesh.loft(bm, [ring([top] * 3), foot])


def star_field(k):
    """One of the five fields between the star's arms, as (y, z) from its middle."""
    a = math.radians(90 + 72 * k)
    pts = [(STAR_R, a + math.radians(2.6 + 66.8 * j / 5)) for j in range(6)] + [(STAR_INNER, a + math.radians(36))]
    return [(r * math.cos(t), r * math.sin(t)) for r, t in pts]


def _fields(bm):
    y0, z0 = STAR
    for side in (1, -1):
        for k in range(5):
            pts = [(y0 + y, z0 + z) for y, z in star_field(k)]
            rings = []
            for lift in (0.3, -FIELD_DEEP):
                rings.append([(side * mm(crown(1333 + y * 1000 * MM, 620 - z * 1000 * MM) + lift), y, z) for y, z in pts])
            mesh.loft(bm, rings)
        mesh.lathe(bm, [(0.0, mm(2.75)), (mm(3), mm(2.75))], (side * mm(CROWN - 0.9), y0, z0), (side, 0, 0), 12)


def _studs(bm):
    for side in (1, -1):
        controls.dome(bm, STAR, side, mm(CROWN - 2.2), mm(CROWN + 0.25), mm(1.95), mm(0.9), 10)


def build():
    for side, name in ((1, "GripLeft"), (-1, "GripRight")):
        panel = made(name, _panel(side), shading.GRIP, 0.3, angle=TURNED, segments=1)
        fine_cut(panel, _one(_grooves, side))
        fine_cut(panel, _one(_fields, side))
    made("GripStuds", _studs, shading.STUDS, 0.3, angle=TURNED, segments=1)


def _one(shape, side):
    """Only the half of a pair of cutters on one side."""
    def build(bm):
        shape(bm)
        far = [v for v in bm.verts if v.co.x * side < 0]
        for v in far:
            bm.verts.remove(v)
    return build
