"""Stamps: the model and gauge at the receiver's front, the selector's letters, and one invented number on the
receiver, the top cover and the bolt carrier."""
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

NUMBER = "419"
LONG_NUMBER = "H 04190626"
BOOST = 2.4  # how much more of the texture the stamped faces get
WHITE = ("BoltCarrier",)
# part: side: ((first column, last column, top row, foot row), (text, column, row of its middle, height in mm), rings (column, row, radius in mm))
STAMPS = {
    "Receiver": {
        "left": ((700.0, 930.0, 86.0, 140.0), ((LONG_NUMBER, 776, 99, 3.2),), ((810, 108, 2.2), (806, 131, 3.0))),
        "right": ((694.0, 934.0, 84.0, 150.0), (("SAIGA-12K", 866, 95.4, 4.4), ("12/76", 857, 126.4, 2.7), ("18,3", 881, 126.4, 2.7), ("S", 770, 98.4, 5.0),
                                               ("F", 770, 142.4, 4.6)),
                  ((718, 109.6, 2.6), (709, 127.6, 3.0), (735, 126.6, 3.0), (804, 108, 2.5)))},
    "TopCover": {
        "left": ((520.0, 580.0, 68.0, 88.0), ((NUMBER, 550, 78, 4.0),), ()),
        "right": ((520.0, 580.0, 68.0, 88.0), (), ())},
    "BoltCarrier": {
        "left": ((758.0, 802.0, 72.0, 88.0), (), ()),
        "right": ((758.0, 802.0, 72.0, 88.0), ((NUMBER, 780, 79.6, 4.0),), ())},
}

_made = {}


def _decal(part, side):
    s = SIGN[side]
    (c0, c1, top, foot), texts, rings = STAMPS[part][side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal("%s_%sStamps%s" % (PREFIX, part, side.title()), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size in texts:
        d.text([text], s * Y(col), Z(row) + mm(size) / 2, height=mm(size), spacing=1.3 if part in WHITE else 1.12, filled=part in WHITE)
    for col, row, r in rings:
        d.ring(s * Y(col), Z(row), mm(r), mm(0.28))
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
        (c0, c1, top, foot), texts, _ = STAMPS[part]["left" if n.x > 0 else "right"]
        return bool(texts) and Y(c1) < c.y < Y(c0) and Z(foot) < c.z < Z(top)
    return on
