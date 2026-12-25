from weapon_kit import mesh
from weapon_kit.engraving import BOOST, SIGN  # noqa: F401
from weapon_kit.markings import Decal
from weapon_kit.pictograms import pictogram

from .frame import K, PREFIX, mm

LINES = (("HK", 414, 6.4), ("G36", 443, 4.8), ("Kal. 5,56 mm x 45", 470, 3.5),
         ("84-001236", 492, 3.4))
TEXT_COL = 1893
WINDOW = (1790.0, 2250.0, 380.0, 610.0)  # columns, then rows
SAFE, SINGLE, FULL = (2093, 2127, 495, 477), (2145, 2179, 540, 522), (2045, 2179, 563, 545)
INDEX = ((2059, 504), (2079, 494.5))


def _decal(side):
    s = SIGN[side]

    def at(c, r):
        return s * K.Y(c), K.Z(r)
    c0, c1, top, foot = WINDOW
    u0, u1 = sorted((s * K.Y(c0), s * K.Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, K.Z(foot), u1 - u0, K.Z(top) - K.Z(foot)))
    for (a, b, v0, v1), count, extra in (
            (SAFE, 2, dict(crossed=True, lead=[at(2086, 491), at(2094, 487)])),
            (SINGLE, 1, dict(lead=[at(2141, 531), at(2146, 531)])),
            (FULL, 5, dict(open_end=True, lead=[at(2072, 546), at(2070, 539)]))):
        pictogram(d, at(a, 0)[0], at(b, 0)[0], K.Z(v0), K.Z(v1), count, -s, **extra)
    d.shape(mesh.strip([at(*p) for p in INDEX], mm(1.5)), 0.0, 0.0, 1.0, filled=True)
    if side == "left":
        for text, row, size in LINES:
            d.text([text], at(TEXT_COL, 0)[0], K.Z(row) + mm(size) / 2, height=mm(size),
                   spacing=1.05)
    return d


_made = {}


def decal(side):
    if side not in _made:
        _made[side] = _decal(side)
    return _made[side]


def names():
    return [PREFIX + "_Markings" + s.title() for s in SIGN]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    c0, c1, top, foot = WINDOW
    return (abs(n.x) > 0.9 and abs(c.x) > mm(20.0) and K.Y(1970) < c.y < K.Y(c1)
            and K.Z(foot) < c.z < K.Z(top))
