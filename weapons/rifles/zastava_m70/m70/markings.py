"""Stamps, of which only the cover's shows bare steel: the selector's positions, the model and calibre on the trunnion, and one invented number on
the receiver, the top cover and the bolt carrier."""
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

NUMBER = "307416"
BOOST = 2.7  # how much more of the texture the stamped faces get
# part: side: ((first column, last column, top row, foot row), (text, column, row of its middle, height in mm))
STAMPS = {
    "Receiver": {
        "left": ((425.0, 498.0, 94.0, 122.0), (("M70 AB2", 446, 99.4, 3.4), (NUMBER, 483, 99.4, 3.4), ("7,62 x 39", 470, 118.6, 3.2))),
        "right": ((351.0, 377.0, 104.0, 125.0), (("R", 357, 109.2, 3.6), ("J", 368.6, 119.4, 3.6)))},
    "TopCover": {
        "left": ((272.0, 296.0, 82.4, 89.0), ()),
        "right": ((270.0, 296.0, 82.4, 89.4), ((NUMBER, 283, 85.9, 3.3),))},
    "BoltCarrier": {
        "left": ((400.0, 424.0, 83.6, 90.4), ()),
        "right": ((400.0, 424.0, 83.0, 90.8), ((NUMBER, 412, 87.0, 3.2),))},
}

_made = {}


def _decal(part, side):
    s = SIGN[side]
    (c0, c1, top, foot), texts = STAMPS[part][side]
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal("%s_%sStamps%s" % (PREFIX, part, side.title()), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size in texts:
        d.text([text], s * Y(col), Z(row) + mm(size) / 2, height=mm(size), spacing=1.12, filled=part == "TopCover")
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
