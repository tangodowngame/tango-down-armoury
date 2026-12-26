import math

from weapon_kit import mesh
from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal, _text_tris

from . import frame
from .frame import PREFIX, P, Y, Z, mm

# (text, column of its middle, row of its foot, height, spacing, how much narrower)
RIGHT = (("FN HERSTAL BELGIUM", 816, 170.5, mm(2.15), 1.12, 1.0), ("N 4183", 600, 160.5, mm(2.0), 1.3, 1.1))
LEFT = (("FABRIQUE NATIONALE HERSTAL", 800, 166, mm(2.15), 1.1, 1.0),)
# the ends of two small pins, flush with the frame
FLUSH = (((709, 226.5), mm(0.55)), ((527.5, 262.5), mm(0.7)))
COLS, ROWS = (490.0, 960.0), (290.0, 130.0)

FIELD = ((253, 306), (261, 300), (300, 299), (340, 299), (370, 298.4), (378, 304), (377, 318), (371, 346), (364, 378), (356, 414), (347.5, 454), (339.5, 492),
         (331.5, 530), (324, 566), (316.5, 600), (309, 636), (302, 670), (295, 703), (288, 737), (283, 755), (277, 761), (200, 763.4), (118, 766),
         (107, 763.4), (103.4, 755), (106, 740), (112.5, 715), (120, 686), (127.5, 657), (136, 630), (145, 604), (153, 581), (160, 562), (170, 540),
         (182, 514), (194, 490), (205, 468), (215, 446), (223.5, 424), (231, 402), (237.4, 380), (243, 358), (248, 336), (251.4, 318))
BOSS = mm(4.5)

_made = {}


def _ring(u, v, r, width, n=40):
    pts = [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    return [mesh.strip([a, b], width) for a, b in zip(pts, pts[1:])]


def _side(side):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in COLS)
    d = Decal(PREFIX + "_Marks" + side.title(), (u0, Z(ROWS[0]), u1 - u0, Z(ROWS[1]) - Z(ROWS[0])))
    for text, col, row, size, spacing, narrow in LEFT if side == "left" else RIGHT:
        y, z = P(col, row)
        for t in _text_tris(text, size, 0.0, z, spacing=spacing):
            t[:, 0] = t[:, 0] * narrow + s * y
            d.tris.append(t)
    if side == "right":
        for at, r in FLUSH:
            y, z = P(*at)
            for quad in _ring(s * y, z, r, mm(0.16), 24):
                d.shape(quad, 0.0, 0.0, 1.0)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _side(side)
    return _made[side]


def _panel(side):
    """The chequered field ("white") and the smooth boss round the screw ("red")."""
    s = SIGN[side]
    field = mesh.fillet([(s * y, z, mm(0.8)) for y, z in (P(*p) for p in FIELD)], 0.0, 3)
    us, vs, m = [p[0] for p in field], [p[1] for p in field], mm(3)
    d = PanelDecal(PREFIX + "_Panel" + side.title(), (min(us) - m, min(vs) - m, max(us) - min(us) + 2 * m,
                                                      max(vs) - min(vs) + 2 * m))
    d.shape(field, cut=False, paint="white")
    y, z = frame.SCREW
    d.shape([(s * y + BOSS * math.cos(math.pi * k / 20), z + BOSS * math.sin(math.pi * k / 20)) for k in range(40)], cut=False, paint="red")
    return d


def panel(side):
    key = "panel_" + side
    if key not in _made:
        _made[key] = _panel(side)
    return _made[key]


def names():
    return [PREFIX + n + s for n in ("_Marks", "_Panel") for s in ("Left", "Right")]
