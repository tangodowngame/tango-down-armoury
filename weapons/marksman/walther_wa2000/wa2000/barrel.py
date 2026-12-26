"""The fluted barrel, the ribbed collar that shows in the window behind it, and the can-shaped flash hider."""
import math

from weapon_kit import mesh, shapes
from weapon_kit.maker import TURNED

from . import frame, shading
from .frame import BORE_Z, MUZZLE_AT, Y, made, mm

R, FLUTES, DEEP, WIDE = 9.55, 6, 2.0, 19.0
FLUTED = (842.0, 1284.0)
BORE = 3.9
COLLAR, COLLAR_R = (374.0, 434.0), 15.4
HIDER, HIDER_R, MOUTH = (1345.0, 1482.5), 15.75, 6.6


def _ring(y, r, depth=0.0):
    """Thirty-six points round the barrel, six to a flute; the middle of one flute faces each side."""
    out = []
    for i in range(FLUTES):
        for turn in (-1.0, -0.62, -0.2, 0.2, 0.62, 1.0):
            a = math.radians(60.0 * i + WIDE * turn)
            k = mm(r - depth * math.sqrt(1.0 - turn * turn))
            out.append((k * math.cos(a), y, BORE_Z + k * math.sin(a)))
    return out


def _barrel(bm):
    a, b = FLUTED
    rings = [_ring(Y(frame.BREECH_COL), 11.0), _ring(Y(820), 11.0), _ring(Y(821), R)]
    tip = ((0.0, 0.0), (1.2, 0.45), (3.4, 0.78), (6.5, 0.97), (9.0, 1.0))
    rings += [_ring(Y(a + t), R, DEEP * d) for t, d in tip] + [_ring(Y(b - t), R, DEEP * d) for t, d in reversed(tip)]
    rings += [_ring(Y(1344.6), R), _ring(Y(1345.6), 8.6), _ring(MUZZLE_AT + mm(0.8), 8.6), _ring(MUZZLE_AT, 7.6)]
    mesh.loft(bm, rings)


def _bore(bm):
    mesh.lathe(bm, [(-mm(2), mm(5.9)), (0, mm(5.0)), (mm(1.4), mm(BORE)), (mm(60), mm(BORE))], (0, MUZZLE_AT, BORE_Z), (0, 1, 0), 24)
    mesh.cylinder(bm, (0, Y(340), BORE_Z), (0, Y(362), BORE_Z), mm(6.1), 20)


def _collar(bm):
    a, b = COLLAR
    r = COLLAR_R
    line = [(a, 11.4), (a, r - 0.8), (a + 1.2, r)]
    for g in (402.0, 420.0):
        line += [(g - 2.2, r), (g - 1.0, r - 1.5), (g + 1.0, r - 1.5), (g + 2.2, r)]
    line += [(b - 1.6, r), (b, r - 1.0), (b, 11.4)]
    # turned from the front back, so that the profile runs along +Y
    shapes.turned(bm, [(Y(c), mm(k)) for c, k in reversed(line)], BORE_Z, 32, closed=True)


def _hider(bm):
    back, front = HIDER
    r = HIDER_R
    y0 = Y(front)
    corner = [(mm(3.2) * (1 - math.cos(t)), mm(r - 3.2) + mm(3.2) * math.sin(t)) for t in (0.0, 0.4, 0.8, 1.2, math.pi / 2)]
    depth = MUZZLE_AT - mm(1.2) - y0
    end = Y(back) - y0
    line = [(depth + mm(0.6), mm(9.3)), (depth, mm(MOUTH)), (mm(1.6), mm(MOUTH)), (0.0, mm(MOUTH + 1.4))] + corner
    line += [(end - mm(1.6), mm(r)), (end - mm(0.5), mm(r - 0.6)), (end, mm(r - 1.8)), (end, mm(9.3))]
    mesh.lathe(bm, line, (0, y0, BORE_Z), (0, 1, 0), 40, closed=True)


def build():
    at = (0.0, Y(frame.BREECH_COL), BORE_Z)
    made("Barrel", _barrel, shading.BARREL, 0.2, at, TURNED, sharp=36, segments=1, cut=_bore)
    shapes.crease(made("BarrelCollar", _collar, shading.COLLAR, 0.2, (0.0, Y(COLLAR[0]), BORE_Z), TURNED, segments=1), 28)
    shapes.crease(made("FlashHider", _hider, shading.HIDER, 0.2, (0.0, Y(HIDER[1]), BORE_Z), TURNED, segments=1), 34)
