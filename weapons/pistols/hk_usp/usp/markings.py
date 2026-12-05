from weapon_kit.decal import Decal

from .frame import Y, Z, mm

SERIAL = "22-012345"


def slide():
    d = Decal("USP_MarkingsSlide", (Y(150), Z(225), Y(780) - Y(150), Z(125) - Z(225)))
    d.text(["HK"], Y(200), Z(137), height=mm(6.2), spacing=0.9)
    d.text(["USP"], Y(285), Z(147), height=mm(4.5))
    d.text([".40 S&W"], Y(550), Z(152), height=mm(3.5))
    d.text(["AE      " + SERIAL], Y(610), Z(203), height=mm(2.2))
    return d


def lever():
    d = Decal("USP_MarkingsLever", (Y(1012), Z(270), Y(1068) - Y(1012), Z(232) - Z(270)))
    d.text(["S"], Y(1025), Z(238), height=mm(2.0), cut=False, paint="white")
    d.text(["F"], Y(1025), Z(251), height=mm(2.0), cut=False, paint="red")
    d.shape([(Y(1040), Z(260)), (Y(1062), Z(260)), (Y(1062), Z(255)), (Y(1040), Z(255))],
            cut=False, paint="white")
    return d


def plaque():
    d = Decal("USP_MarkingsPlaque", (Y(850), Z(670), Y(1015) - Y(850), Z(612) - Z(670)))
    d.text(["HK"], Y(897), Z(624), height=mm(5.6), spacing=0.9)
    d.text(["USP"], Y(972), Z(630), height=mm(4.2))
    return d


DECALS = {"slide": slide, "lever": lever, "plaque": plaque}
_made = {}


def decal(name):
    if name not in _made:
        _made[name] = DECALS[name]()
    return _made[name]


def names():
    return [decal(n).name for n in DECALS]
