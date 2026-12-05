from weapon_kit.decal import Decal

from .frame import Y, Z, mm


def _box(d, c0, r0, c1, r1, stroke):
    u0, u1, v0, v1 = Y(c0), Y(c1), Z(r1), Z(r0)
    for a, b in (((u0, v0), (u1, v0 + stroke)), ((u0, v1 - stroke), (u1, v1)),
                 ((u0, v0), (u0 + stroke, v1)), ((u1 - stroke, v0), (u1, v1))):
        d.shape([a, (b[0], a[1]), b, (a[0], b[1])])


def slide():
    d = Decal("G17_MarkingsSlide", (Y(100), Z(170), Y(620) - Y(100), Z(90) - Z(170)))
    _box(d, 117, 102, 182, 157, mm(0.6))
    d.text(["GLOCK"], Y(150), Z(124), height=mm(2.3), spacing=0.9)
    d.text(["17"], Y(236), Z(117), height=mm(4.2))
    d.text(["Gen 4"], Y(281), Z(126), height=mm(2.6))
    d.text(["AUSTRIA"], Y(388), Z(122), height=mm(2.5))
    d.text(["9x19"], Y(563), Z(120), height=mm(3.2))
    return d


def plaque():
    d = Decal("G17_MarkingsPlaque", (Y(1045), Z(705), Y(1142) - Y(1045), Z(635) - Z(705)))
    _box(d, 1057, 642, 1130, 697, mm(0.7))
    d.text(["GLOCK"], Y(1093), Z(664), height=mm(2.6), spacing=0.9)
    return d


DECALS = {"slide": slide, "plaque": plaque}
_made = {}


def decal(name):
    if name not in _made:
        _made[name] = DECALS[name]()
    return _made[name]


def names():
    return [decal(n).name for n in DECALS]
