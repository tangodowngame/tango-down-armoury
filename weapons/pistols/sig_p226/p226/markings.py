import math

from weapon_kit import mesh
from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal, _text_tris

from .frame import PREFIX, Y, Z, mm

COLS, ROWS = (90.0, 960.0), (300.0, 50.0)
SLANT = math.tan(math.radians(14))
# (text, column of its middle, row of its top, height, spacing, slanted)
LEFT = (("SIG", 238, 76, mm(2.9), 0.98, True), ("SAUER", 298, 89, mm(3.3), 0.98, True))
RIGHT = (("P226", 336, 78, mm(3.2), 1.0, True), ("MADE IN W. GERMANY", 330, 103, mm(1.35), 1.0, True),
         ("U 604 218", 467, 84, mm(1.9), 1.1, False), ("U 604 218", 595, 274, mm(1.9), 1.1, False))
PIN, PIN_R = (872, 86), mm(1.6)

FIELD = ((930, 362), (1040, 362), (1068, 376), (1095, 400), (1115, 440), (1130, 480), (1155, 530), (1180, 585),
         (1202, 640), (1218, 690), (1227, 740), (1230, 800), (1228, 845), (1217, 857), (1052, 863), (1036, 850),
         (1018, 790), (995, 720), (972, 650), (951, 575), (938, 510), (931, 460), (925, 440))
SCREW_WELL = mm(4.9)

_made = {}


def _ring(cx, cy, r, width, n=28):
    pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    return [mesh.strip([a, b], width) for a, b in zip(pts, pts[1:])]


def _side(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in COLS)
    d = Decal(PREFIX + "_Marks" + side.title(), (u0, Z(ROWS[0]), u1 - u0, Z(ROWS[1]) - Z(ROWS[0])))
    for text, col, row, size, spacing, slanted in LEFT if side == "left" else RIGHT:
        foot = Z(row) - size
        tris = _text_tris(text, size, s * Y(col), foot, spacing=spacing)
        if slanted:
            for t in tris:
                t[:, 0] += (t[:, 1] - foot) * SLANT
        d.tris += tris
    for quad in _ring(s * Y(PIN[0]), Z(PIN[1]), PIN_R, mm(0.22)):
        d.shape(quad, 0.0, 0.0, 1.0)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _side(side)
    return _made[side]


def _panel(side):
    """The chequered field ("white") and the plain ring round each screw ("red")."""
    from .grips import SCREWS
    s = SIGN[side]
    field = [(s * Y(c), Z(r)) for c, r in FIELD]
    us, vs, m = [p[0] for p in field], [p[1] for p in field], mm(2)
    d = PanelDecal(PREFIX + "_Panel" + side.title(), (min(us) - m, min(vs) - m, max(us) - min(us) + 2 * m,
                                                      max(vs) - min(vs) + 2 * m))
    d.shape(field, cut=False, paint="white")
    for (col, row), _ in SCREWS:
        u, v = s * Y(col), Z(row)
        d.shape([(u + SCREW_WELL * math.cos(math.pi * k / 20), v + SCREW_WELL * math.sin(math.pi * k / 20))
                 for k in range(40)], cut=False, paint="red")
    return d


def panel(side):
    key = "panel_" + side
    if key not in _made:
        _made[key] = _panel(side)
    return _made[key]


def names():
    return [PREFIX + n + s for n in ("_Marks", "_Panel") for s in ("Left", "Right")]


BOOST = 1.35


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return abs(n.x) > 0.9 and abs(c.x) > mm(11.8) and c.y < Y(COLS[1])
