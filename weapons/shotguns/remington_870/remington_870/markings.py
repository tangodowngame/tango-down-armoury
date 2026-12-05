from weapon_kit.decal import Decal

from .frame import Y, Z, mm


def barrel():
    d = Decal("R870_MarkingsBarrel", (-Y(1630), Z(46), Y(1630) - Y(1770), Z(30) - Z(46)))
    d.text(["REMINGTON ILION, N.Y."], -Y(1698.5), Z(35), height=mm(2.6))
    return d


DECALS = {"barrel": barrel}
_made = {}


def decal(name):
    if name not in _made:
        _made[name] = DECALS[name]()
    return _made[name]


def names():
    return [decal(n).name for n in DECALS]
