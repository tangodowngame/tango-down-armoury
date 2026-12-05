from weapon_kit.markings import Decal

from . import lower
from .frame import P, Y, Z, mm

SERIAL = "A 01234"
WELL_FRONT_COL, WELL_REAR_COL, WELL_TOP_ROW = 551.0, 466.0, 106.0


def left():
    d = Decal("PSG1_MarkingsLeft", (Y(WELL_FRONT_COL) - mm(6.0), Z(170.0),
                                    Y(lower.SELECTOR_AT[0] - 30) - Y(WELL_FRONT_COL) + mm(6.0),
                                    Z(100.0) - Z(170.0)))
    u = Y(WELL_FRONT_COL) + 0.56 * (Y(WELL_REAR_COL) - Y(WELL_FRONT_COL))
    top = Z(WELL_TOP_ROW) - mm(6.0)
    cap = mm(3.0)
    d.text(["PSG1"], u - mm(3.6), top, height=cap, align="RIGHT")
    d.ring(u, top - cap / 2, mm(2.3), mm(0.35))
    d.text(["D"], u, top - mm(0.6), height=mm(1.8))
    d.text([SERIAL], u + mm(3.6), top, height=cap, align="LEFT")
    d.text(["HK Cal. 7,62x51"], u, top - mm(5.2), height=mm(2.5))
    hub = P(*lower.SELECTOR_AT)
    d.dot(hub[0] - mm(8.0), hub[1] + mm(8.0), mm(1.0), filled=True)
    return d


DECALS = {"left": left}
_made = {}


def decal(name):
    if name not in _made:
        _made[name] = DECALS[name]()
    return _made[name]


def names():
    return ["PSG1_MarkingsLeft"]
