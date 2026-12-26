"""The round plastic fore-end with its chequered panels, and the pistol grip."""
import math

from weapon_kit import mesh
from weapon_kit.ak import black_grip
from weapon_kit.shapes import crease, lerp_line, smooth

from . import shading
from .frame import AK_GRIP, Y, Z, curve, made, mm, pts

BACK, NOSE = 944.8, 1356.2
HALF = mm(24.6)
TOP = 48.8
# column, row: the outline under and over it, and the crease between the wide body and the hump beside the gas tube
FOOT = curve([(944.8, 144.2), (946.4, 146.0), (950, 147.7), (957, 149.3), (966, 150.2), (977, 150.6), (990, 150.2), (1050, 147.6), (1240, 141.7),
              (1290, 140.4), (1304, 139.9), (1316, 138.1), (1328, 135.1), (1336, 132.2), (1343, 129.0), (1348, 126.2), (1351.6, 123.2),
              (1354.2, 119.6), (1355.6, 114.8), (1356.2, 108.0)])
OVER = [(944.8, TOP), *curve([(1336.6, TOP), (1341, 54), (1345.3, 60), (1349.2, 66), (1352.2, 72), (1354.4, 78.4), (1355.7, 85), (1356.2, 90)])]
CREASE = curve([(944.8, 54.6), (953, 57.2), (962, 62.2), (975, 68.6), (990, 73.8), (1010, 77.8), (1030, 79.9), (1052, 81.0), (1150, 81.2), (1250, 81.2),
                (1278, 81.0), (1290, 78.8), (1302, 74.0), (1314, 67.0), (1325, 59.4), (1334, 54.8), (1344, 60.4), (1351, 72.4), (1356.2, 92.4)])
STATIONS = (944.8, 946.4, 949.4, 953, 957.6, 962.4, 968, 975, 982, 990, 1000, 1010, 1020, 1032, 1050, 1150, 1250, 1270, 1279, 1286, 1293, 1300, 1307, 1314,
            1320, 1326, 1331.4, 1336.6, 1341.4, 1345.6, 1349.2, 1352, 1354.2, 1355.6, 1356.2)
STEP = mm(3.2)
NUT = [(595.6, 156, 0), (595.6, 164, 0.6), (597.6, 167.2, 1.0), (604.6, 167.2, 1.6), (607.3, 162, 0.6), (607.3, 156, 0)]


def _half(col):
    back = 0.955 + 0.045 * smooth((col - BACK) / 9.0)
    t = min(1.0, max(0.0, (col - 1306) / (NOSE - 1306)))
    return HALF * back * max(0.47, (1 - t ** 2.5) ** (1 / 2.5))


def _side(col):
    """(half width, height) up the right side from the middle of the foot, in metres."""
    foot, top, half = Z(lerp_line(FOOT, col)), Z(lerp_line(OVER, col)), _half(col)
    fold = Z(lerp_line(CREASE, col))
    high = top - foot
    side = foot + min(mm(18.6), 0.44 * high)
    out = []
    for k in range(9):
        a = math.radians(-90 + 90 * k / 8)
        c, s = math.cos(a), math.sin(a)
        out.append((half * abs(c) ** (2 / 2.25), side + (side - foot) * math.copysign(abs(s) ** (2 / 2.25), s)))
    # how far the hump has come out of the body: nothing at either end
    full = smooth((top - fold - mm(3.4)) / mm(9.0))
    step, e = STEP * full, mm(0.9) * min(1.0, high / mm(40))
    out += [(half, max(fold - e, side + (fold - side) * 0.7)), (half - mm(0.25) - step * 0.10, fold - e * 0.25), (half - mm(0.5) - step * 0.55, fold)]
    inner = half - mm(0.7) - step
    crown = inner - (inner - mm(9.0)) * (0.25 + 0.75 * full)
    low = fold + e * 0.5
    for k in range(7):
        a = math.radians(90 * k / 6)
        n = 2.0 + 0.5 * full
        out.append((crown + (inner - crown) * math.cos(a) ** (2 / n), low + (top - low) * math.sin(a) ** (2 / n)))
    return out


def _fore_end(bm):
    rings = []
    for col in STATIONS:
        side = _side(col)
        rings.append([(x, Y(col), z) for x, z in side + [(-x, z) for x, z in reversed(side[1:])]])
    mesh.loft(bm, rings)


def _nut(bm):
    """The nut that holds the grip, in front of its neck."""
    mesh.slab(bm, pts(NUT), -mm(5.0), mm(5.0), mm(0.6), steps=1)


def build():
    crease(made("ForeEnd", _fore_end, shading.FORE_END, 0.3, angle=179, segments=1), 34)
    crease(made("Grip", lambda bm: black_grip.grip(bm, AK_GRIP), shading.GRIP, 0.3, angle=179, segments=1), 50)
    made("GripMount", lambda bm: black_grip.mount(bm, AK_GRIP), shading.STEEL, 0.3, segments=1)
    made("GripNut", _nut, shading.LATCH, 0.3, segments=1)
