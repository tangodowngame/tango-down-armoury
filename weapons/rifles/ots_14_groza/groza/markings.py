"""White-filled stamps: the model on the receiver and on the housing's rail, and the safety's two positions. The
suffix on the rail is the one the version with a foregrip should carry; no picture shows it."""
from weapon_kit.engraving import SIGN, Engraving
from weapon_kit.markings import Decal

from .frame import BODY, PREFIX, P, RECEIVER, Y, Z, mm

BOOST = 1.8
# part: side: ((first column, last column, top row, foot row), (text, column, row of its middle, height in mm))
STAMPS = {
    "Receiver": {
        "right": ((640.0, 880.0, 418.0, 500.0), (("ОЦ 14-4А", 829, 434, 4.9), ("АВ", 663, 447, 4.0), ("ОД", 663, 482, 3.4))),
        "left": ((760.0, 960.0, 430.0, 490.0), (("ТН 0147", 862, 440, 3.6),))},
    "Housing": {
        "right": ((1100.0, 1330.0, 455.0, 495.0), (("ОЦ-14-4А-01", 1210, 474, 4.4),)),
        "left": ((1100.0, 1330.0, 455.0, 495.0), ())},
}
SKIN = {"Receiver": RECEIVER - mm(0.6), "Housing": BODY + mm(0.6)}

_made = {}


def _decal(part, side):
    s = SIGN[side]
    (c0, c1, top, foot), texts = STAMPS[part][side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal("%s_%sStamps%s" % (PREFIX, part, side.title()), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size in texts:
        y, z = P(col, row)
        d.text([text], s * y, z + mm(size) / 2, height=mm(size), spacing=1.1, filled=side == "right")
    return d


def decal(part):
    def of(side):
        if (part, side) not in _made:
            _made[part, side] = _decal(part, side)
        return _made[part, side]
    return of


def letters(part):
    return Engraving(decal(part), SKIN[part], -1.0, white=(0.52, 0.51, 0.48))


def names():
    return ["%s_%sStamps%s" % (PREFIX, p, s.title()) for p in STAMPS for s in SIGN]


def on_stamps(part):
    def on(face):
        c, n = face.calc_center_median(), face.normal
        if abs(n.x) < 0.9 or abs(c.x) < SKIN[part]:
            return False
        (c0, c1, top, foot), texts = STAMPS[part]["left" if n.x > 0 else "right"]
        return bool(texts) and Y(c1) - mm(60) < c.y < Y(c0) + mm(60) and Z(foot) < c.z < Z(top)
    return on
