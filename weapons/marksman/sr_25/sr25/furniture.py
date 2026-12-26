"""The fixed A2 stock, on the M16 family's section with this rifle's own profile, and the A2 pistol grip."""
import math

from m4 import m16_stock
from weapon_kit import mesh
from weapon_kit.shapes import lerp_line

from . import frame, shading, shared
from .frame import BORE_Z, BUTT_Y, P, Y, made, mm, up

FRONT_COL = 1136.0
FRONT_Y = Y(FRONT_COL)
PLATE = mm(10.4)
TOP, TOE = 17.8, -107.6
# height over the bore, and how far forward the butt's face lies there: it curves in towards the toe
CURVE = [(-107.6, 18.8), (-92.0, 14.6), (-77.0, 10.6), (-62.0, 7.0), (-47.0, 4.3), (-32.0, 2.2), (-17.0, 0.9), (-2.0, 0.2), (17.8, 0.0)]
LEVELS = (0.2, 0.4, 0.6, 0.8)  # where the sides are divided so that the butt can follow it
# column of the side picture, how far the underside lies below the bore
UNDER = [(1136, 36.6), (1120, 37.0), (1040, 39.4), (945, 43.8), (900, 47.6), (745, 59.9), (600, 72.2), (445, 85.6), (300, 97.4), (190, 105.0), (130, 107.6)]
# the stock's half width above and below, at its front and at the butt
WIDTH = [(0.0, (17.6, 16.4)), (0.5, (17.7, 17.8)), (1.0, (18.0, 19.2))]


def _back(z):
    return mm(lerp_line(CURVE, max(TOE, min(TOP, z))))


def _section(d, bottom, inset=0.0):
    (a, (t0, b0)), (b, (t1, b1)) = next(p for p in zip(WIDTH, WIDTH[1:]) if d <= p[1][0] + 1e-9)
    k = (d - a) / (b - a)
    top, low = t0 + (t1 - t0) * k, b0 + (b1 - b0) * k
    return _divided(m16_stock._section(mm(TOP - inset), mm(bottom + inset), mm(top - inset), mm(low - inset), mm(17.6 - 2.2 * d - inset), mm(10 + 2.4 * d - inset)))


def _divided(ring):
    n, out = len(ring), []
    tall = sorted(range(n), key=lambda i: abs(ring[i][1] - ring[(i + 1) % n][1]))[-2:]
    for i, (x, z) in enumerate(ring):
        out.append((x, z))
        if i in tall:
            u, v = ring[(i + 1) % n]
            out += [(x + (u - x) * t, z + (v - z) * t) for t in LEVELS]
    return out


def _loft(bm, rings):
    """Closes both ends with strips from side to side, because a curved end is no flat face."""
    vs = mesh.loft(bm, rings, cap=False)
    n = len(vs[0])
    for ring, turn in ((vs[0], -1), (vs[-1], 1)):
        for i in range(-(len(LEVELS) + m16_stock.N_BOTTOM // 2), m16_stock.N_TOP // 2):
            row = [ring[i % n], ring[(i + 1) % n], ring[(m16_stock.N_TOP - i - 1) % n], ring[(m16_stock.N_TOP - i) % n]]
            mesh._face(bm, list(dict.fromkeys(row))[::turn])


def _ring(y, sec, share):
    return [(x, y - _back(z * 1000) * share, BORE_Z + z) for x, z in sec]


def _stock(bm):
    length, rings = BUTT_Y - FRONT_Y, []
    line = sorted((Y(c), -low) for c, low in UNDER)
    stations = [0.0, 0.09, 0.15, 0.176, 0.22, 0.36, 0.56, 0.76, 0.87]
    for d in stations:
        y = FRONT_Y + d * length
        rings.append(_ring(y, _section(d, lerp_line(line, y)), max(0.0, (d - 0.4) / 0.6) ** 1.5))
    end = BUTT_Y - PLATE
    rings += [_ring(end - mm(0.8), _section(1.0, TOE), 1.0), _ring(end, _section(1.0, TOE, 0.7), 1.0)]
    _loft(bm, rings)


def _window(bm):
    """The opening each side in front, where the end of the spring's tube shows."""
    mesh.box(bm, (-mm(30), FRONT_Y - mm(5), up(-9.5)), (mm(30), FRONT_Y + mm(4.6), up(13.8)))


def _plate(bm):
    a, b = BUTT_Y - PLATE, BUTT_Y
    rings = [_ring(a, _section(1.0, TOE, 0.7), 1.0), _ring(a + mm(0.8), _section(1.0, TOE), 1.0)]
    r = 4.0
    for k in range(3):
        t = math.pi / 2 * k / 2
        rings.append(_ring(b - mm(r) + mm(r) * math.sin(t), _section(1.0, TOE, r * (1 - math.cos(t))), 1.0))
    _loft(bm, rings)


DOOR = (-84.0, -20.0, 11.0)
SCREWS = ((-4.0, 5.0), (-28.0, 3.5))


def _plate_cuts(bm):
    """The line round the storage door, and the two screws' seats."""
    z0, z1, half = DOOR

    def line(grow, deep):
        ring = mesh.rounded_rect(0.0, mm(half + grow), mm(z0 - grow), mm(z1 + grow), mm(3 + grow), mm(5 + grow), corner=2)
        return [(x, BUTT_Y - _back(z * 1000) - mm(deep), BORE_Z + z) for x, _, z in ring]
    rows = [line(0.55, -3), line(0.55, 1.5), line(-0.55, 1.5), line(-0.55, -3)]
    vs = [[bm.verts.new(p) for p in row] for row in rows]
    for a, b in zip(vs, vs[1:] + vs[:1]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            mesh._face(bm, (a[i], a[j], b[j], b[i]))
    for z, r in SCREWS:
        mesh.lathe(bm, [(0, mm(r)), (mm(8), mm(r))], (0, BUTT_Y - _back(z) - mm(2.2), up(z)), (0, 1, 0), 14)


def _screws(bm):
    for z, r in SCREWS:
        mesh.lathe(bm, [(0, mm(r - 0.6)), (mm(2.2), mm(r - 0.6)), (mm(2.8), mm(r - 1.2)), (mm(2.8), 0.0)], (0, BUTT_Y - _back(z) - mm(3.5), up(z)), (0, 1, 0), 12)


def _collar(bm):
    """The end of the spring's tube, seen between the stock and the receiver."""
    y0, y1 = Y(1141), FRONT_Y + mm(6)
    mesh.lathe(bm, [(0, mm(14)), (0, mm(15.4)), (y1 - y0, mm(15.4)), (y1 - y0, mm(14))], (0, y0, BORE_Z), (0, 1, 0), 24, closed=True)


SWIVEL_COL = 236.0


def _swivel(bm):
    y0 = m16_stock.BUTT_Y - m16_stock.RAKE - m16_stock.SWIVEL_BACK
    z0 = m16_stock._underside(y0 + mm(4))
    y = Y(SWIVEL_COL)
    z = up(-lerp_line(sorted((c, low) for c, low in UNDER), SWIVEL_COL))
    before = set(bm.verts)
    m16_stock._swivel(bm)
    for v in bm.verts:
        if v not in before:
            v.co.y += y - y0
            v.co.z += z - z0 - mm(2.1)


# the grip: its front strap and back strap at matching stations, and its half width there
GRIP = [((1448, 666.0), (1309, 666.0), 14.2), ((1449, 690), (1306, 690), 14.3), ((1449, 722), (1299, 722), 14.4), ((1449, 756), (1280, 752), 14.4),
        ((1448.4, 788), (1255, 788), 14.4), ((1436, 797), (1248, 800), 14.3), ((1418, 829), (1228, 832), 14.0), ((1414, 846), (1218, 849), 13.9),
        ((1424, 864), (1208, 862), 13.7), ((1431, 879), (1200, 874), 13.5), ((1424, 890), (1192, 886), 13.4), ((1396, 891.5), (1186, 896), 13.4),
        ((1379, 903), (1178, 908), 13.4), ((1366, 926), (1166, 928), 13.5), ((1351, 960), (1148, 952), 13.9), ((1336, 988), (1131, 974), 14.4),
        ((1332, 1004), (1122, 985), 14.9), ((1339, 1020), (1117, 997), 15.4), ((1342, 1036), (1116, 1008), 15.4), ((1336, 1051), (1121, 1016), 14.6),
        ((1326, 1052), (1131, 1019), 13.4)]
SEGS = 22


def _grip(bm):
    rings = []
    for f, b, half in GRIP:
        fy, fz = P(*f)
        by, bz = P(*b)
        ring = []
        for i in range(SEGS):
            a = 2 * math.pi * i / SEGS
            c, s = math.cos(a), math.sin(a)
            u = math.copysign(abs(c) ** 0.72, c)
            w = mm(half) * math.copysign(abs(s) ** 0.80, s) * (1.0 - 0.10 * max(0.0, u) ** 2)
            t = (u + 1) / 2
            ring.append((w, by + (fy - by) * t, bz + (fz - bz) * t))
        rings.append(ring)
    mesh.loft(bm, rings)


def build(lower):
    plastic = shading.PLASTIC
    stock = made("Stock", _stock, shading.STOCK, 0.4, (0.0, FRONT_Y, BORE_Z), 179, sharp=40, segments=1, cut=_window)
    made("ButtPlate", _plate, shading.STOCK, 0.2, (0.0, BUTT_Y, BORE_Z), 60, segments=1, parent=stock, cut=_plate_cuts)
    made("ButtScrews", _screws, shading.STEEL, 0.2, (0.0, BUTT_Y, BORE_Z), 60, segments=1, parent=stock)
    made("StockCollar", _collar, shading.STEEL, 0.2, (0.0, FRONT_Y, BORE_Z), 60, segments=1, parent=stock)
    shared.tidy(made("SlingSwivel", _swivel, shading.STEEL, 0.2, parent=stock), 40)
    made("Grip", _grip, plastic, 0.4, (0.0, *P(1370, 668)), 50, segments=1, parent=lower)
