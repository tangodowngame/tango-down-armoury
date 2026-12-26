"""Stamps: the selector's positions, the model and calibre on the front trunnion, and one invented number on
the receiver, the top cover and the bolt carrier."""
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

NUMBER = "728"
LONG_NUMBER = "0317 2728"
BOOST = 2.7  # how much more of the texture the stamped faces get
WHITE = ("BoltCarrier",)
# part: side: ((first column, last column, top row, foot row), (text, column, row of its middle, height in mm))
STAMPS = {
    "Receiver": {
        "left": ((790.0, 956.0, 108.0, 160.0), (("AK-103", 822, 119, 3.6), ("7,62x39", 822, 131, 2.8), (LONG_NUMBER, 900, 137, 3.2))),
        "right": ((742.0, 776.0, 122.0, 168.0), (("AB", 760, 139, 3.0), ("OD", 760, 160, 3.0)))},
    "TopCover": {
        "left": ((520.0, 580.0, 82.0, 100.0), ((NUMBER, 550, 91, 4.0),)),
        "right": ((520.0, 580.0, 82.0, 100.0), ())},
    "BoltCarrier": {
        "left": ((780.0, 820.0, 86.0, 104.0), ()),
        "right": ((780.0, 820.0, 86.0, 104.0), ((NUMBER, 800, 96, 4.0),))},
}

_made = {}


def _decal(part, side):
    s = SIGN[side]
    (c0, c1, top, foot), texts = STAMPS[part][side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal("%s_%sStamps%s" % (PREFIX, part, side.title()), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size in texts:
        d.text([text], s * Y(col), Z(row) + mm(size) / 2, height=mm(size), spacing=1.12, filled=part in WHITE)
    return d


def decal(part):
    def of(side):
        if (part, side) not in _made:
            _made[part, side] = _decal(part, side)
        return _made[part, side]
    return of


def names():
    return ["%s_%sStamps%s" % (PREFIX, p, s.title()) for p in STAMPS for s in SIGN]


def on_stamps(part, deep):
    """Whether a face carries this part's stamps; `deep` is how far out such a face must stand."""
    def on(face):
        c, n = face.calc_center_median(), face.normal
        if abs(n.x) < 0.9 or abs(c.x) < deep:
            return False
        (c0, c1, top, foot), texts = STAMPS[part]["left" if n.x > 0 else "right"]
        return bool(texts) and Y(c1) < c.y < Y(c0) and Z(foot) < c.z < Z(top)
    return on
