"""The maker's line and number on the left of the upper housing, spot welds, and the selector's dots."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

SIGN = {"left": 1, "right": -1}
SPAN = ((495.0, 750.0), (52.0, 135.0))
DIAL = ((655.0, 690.0), (98.0, 134.0))
LINE = (("P. BERETTA AR 70/90 CAL. 5.56 NATO", 606, 69.6, 2.5, 1.08), ("A 01234 G", 684.5, 69.6, 2.7, 1.3), ("PAT. PENDING", 715, 64.6, 1.6, 1.1))
WELDS = {"left": ((554, 85), (622.6, 109.6), (636, 110), (623, 121), (527, 115), (521, 127.6), (540, 114), (576.4, 131), (646, 125), (708, 111), (706, 123), (722, 128)),
         "right": ((590, 85), (623, 107.6), (640, 120), (548, 114.6), (570, 114.6), (640, 104), (700, 107), (706, 122), (712, 90), (560, 90))}
SETTINGS = {"white": ((668.6, 107.8),), "red": ((663.6, 113.4), (666.2, 122.6))}
_made = {}


def _blank(name, side, span):
    s = SIGN[side]
    (c0, c1), (r0, r1) = span
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    return Decal("%s_%s%s" % (PREFIX, name, side.title()), (u0, Z(r1), u1 - u0, Z(r0) - Z(r1))), s


def _receiver(side):
    d, s = _blank("Receiver", side, SPAN)
    if side == "left":
        for text, col, row, size, spacing in LINE:
            d.text([text], s * Y(col), Z(row) + mm(size) / 2, height=mm(size), spacing=spacing)
    for col, row in WELDS[side]:
        d.ring(s * Y(col), Z(row), mm(2.4), mm(0.36))
    return d


def _settings(side, colour):
    d, s = _blank("Settings%s" % colour.title(), side, DIAL)
    for col, row in SETTINGS[colour]:
        d.dot(s * Y(col), Z(row), mm(1.35), filled=True)
    return d


def receiver(side):
    if side not in _made:
        _made[side] = _receiver(side)
    return _made[side]


def settings(side, colour):
    if (side, colour) not in _made:
        _made[side, colour] = _settings(side, colour)
    return _made[side, colour]


def names():
    return ["%s_%s%s" % (PREFIX, n, s.title()) for n in ("Receiver", "SettingsWhite", "SettingsRed") for s in SIGN]


def on_line(face):
    c, n = face.calc_center_median(), face.normal
    return n.x > 0.9 and Z(76) < c.z < Z(60) and c.x > mm(21)


def on_dial(face):
    return abs(face.normal.x) > 0.9
