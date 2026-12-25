import math

from weapon_kit import mesh
from weapon_kit.decal import Decal as PanelDecal
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal

from . import grips
from .frame import PREFIX, Y, Z, mm

FRAME_RIGHT = (("UNITED STATES PROPERTY", 781, 277, mm(1.95), 1.12), ("No 2174063", 797, 307, mm(2.2), 1.06),
               ("M1911A1  U.S. ARMY", 1192, 273, mm(1.95), 1.22))
SLIDE_LEFT = (("MODEL 1911A1  CAL. .45", 1240, 168, mm(2.4), 1.08),)
PROOF_LEFT = (("P", 640, 606, mm(2.0), 1.0),)
SPAN = {"right": ((600.0, 1360.0), (345.0, 262.0)), "left": ((600.0, 1480.0), (640.0, 150.0))}

FIELD = ((434, 300), (470, 293), (530, 292), (590, 299), (645, 316), (696, 348), (662, 482), (627, 520), (618, 560),
         (618, 600), (432, 1186), (404, 1194), (330, 1158), (250, 1143), (146, 1140), (142, 1128), (112, 1082),
         (116, 1056), (171, 916), (231, 771), (296, 636), (351, 501), (398, 396))
RING = (mm(4.6), mm(3.5))

_made = {}


def _side(side):
    s = SIGN[side]
    cols, rows = SPAN[side]
    u0, u1 = sorted(s * Y(c) for c in cols)
    d = Decal(PREFIX + "_Marks" + side.title(), (u0, Z(rows[0]), u1 - u0, Z(rows[1]) - Z(rows[0])))
    for text, col, row, size, spacing in FRAME_RIGHT if side == "right" else SLIDE_LEFT + PROOF_LEFT:
        d.text([text], s * Y(col), Z(row), height=size, spacing=spacing)
    return d


def decal(side):
    if side not in _made:
        _made[side] = _side(side)
    return _made[side]


def _circle(u, v, r, n=40):
    return [(u + r * math.cos(2 * math.pi * k / n), v + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _panel(side):
    """The chequered field ("white") and the smooth rings round the screws ("red")."""
    s = SIGN[side]
    field = [(s * Y(c), Z(r)) for c, r in FIELD]
    us, vs = [p[0] for p in field], [p[1] for p in field]
    m = mm(2)
    d = PanelDecal(PREFIX + "_Panel" + side.title(), (min(us) - m, min(vs) - m, max(us) - min(us) + 2 * m,
                                                      max(vs) - min(vs) + 2 * m))
    d.shape(field, cut=False, paint="white")
    for (col, row), _ in grips.SCREWS:
        u, v = s * Y(col), Z(row)
        d.shape(_circle(u, v, RING[0]), cut=False, paint="red")
        for r in RING:
            line = _circle(u, v, r)
            for a, b in zip(line, line[1:] + line[:1]):
                d.shape(mesh.strip([a, b], mm(0.22)))
    return d


def panel(side):
    key = "panel_" + side
    if key not in _made:
        _made[key] = _panel(side)
    return _made[key]


def names():
    return [PREFIX + n + s for n in ("_Marks", "_Panel") for s in ("Left", "Right")]
