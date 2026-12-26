"""The carry case: base with its foam, lid, latches and handle, all drawn with the lid shut."""
import math

from . import sizes as z
from .shapes import Shape, curve, frame, rrect

STEPS = 5
ALONG_U = frame((0, 0, 0), (0, 1, 0), (0, 0, 1))


def ring(grow, w):
    return rrect(z.HALF_U + grow, z.HALF_V + grow, z.CORNER + grow, STEPS, w)


def rivet(s, u, v, w, r=2.6, front=True):
    across = (1, 0, 0) if front else (-1, 0, 0)
    s.lathe([(r, -0.2), (r, 0.4), (r * 0.6, 0.8), (0, 0.9)], 16, "steel", frame((u, v, w), across, (0, 0, 1)))


def hinge(s, u, reach, leaf, key="steel"):
    for a, b in reach:
        s.loft([[(5 * math.cos(math.pi * k / 4), 5 * math.sin(math.pi * k / 4), x) for k in range(8)] for x in (a, b)],
               key, place=frame((u, z.HINGE_V, z.HINGE_W), (0, 1, 0), (0, 0, 1)), sharp=50)
    s.box((u - 22.5, 149.4, leaf[0]), (u + 22.5, 152.0, leaf[1]), key, drop=("-y",))


def base(high):
    s = Shape("base")
    s.loft([ring(-3, 0), ring(0, 4), ring(0, 65), ring(z.RIM, 67.5), ring(z.RIM, z.BASE_TOP), ring(-6, z.BASE_TOP),
            ring(-7.5, z.FOAM - 2)], "shell", last=False)
    s.share(0.3, lambda n: n.z < -0.9)
    for side in (-1, 1):
        x0, x1 = sorted((side * (z.HALF_U - 0.8), side * (z.HALF_U + 3)))
        for w in (12, 30, 48):
            s.box((x0, -104, w), (x1, 104, w + 8), "shell", drop=("-x" if side > 0 else "+x",))
        for u in (80, 164):
            s.box((side * u - 5, -z.HALF_V - 3, 8), (side * u + 5, -z.HALF_V + 0.8, 60), "shell", drop=("+y",))
        for u in (40, 110):
            s.box((side * u - 5, z.HALF_V - 0.8, 8), (side * u + 5, z.HALF_V + 3, 60), "shell", drop=("-y",),
                  weight=0.6)
        hinge(s, side * z.HINGE_U, ((-25, -9.6), (9.6, 25)), (67.6, 75.9))
        for off in (-18.5, 18.5):
            c = side * z.LATCH_U + off
            s.box((c - 2.5, -158, 47), (c + 2.5, -145.2, 60), "steel", chamfer=1.2, drop=("+y",))
        c = side * z.HANDLE_U
        s.box((c - 7.5, -162.5, 47), (c + 7.5, -145.2, 62), "rubber", chamfer=1.5, drop=("+y",))
    wells = [[(-142, -126, 0), (142, -126, 0), (142, -24, 0), (-142, -24, 0)],
             [(-141, 8, 0), (141, 8, 0), (141, 126, 0), (-141, 126, 0)]]
    s.sheet(ring(-6.7, 0), wells, "foam", place=frame((0, 0, z.FOAM), (1, 0, 0), (0, 1, 0)))
    for well in wells:
        s.loft([[(x, y, w) for x, y, _ in reversed(well)] for w in (z.FOAM, z.POCKET)][::-1], "foam",
               first=False, last=False, weight=0.35)
        s.sheet(well, [], "foam", weight=0.12, place=frame((0, 0, z.POCKET), (1, 0, 0), (0, 1, 0)))
    if high:
        for side in (-1, 1):
            for off in (-18, 0, 18):
                rivet(s, side * z.HINGE_U + off, 152.0, 71.5, 1.8, front=False)
        s.box((-78, -z.HALF_V - z.RIM - 0.45, 68), (-34, -z.HALF_V, z.BASE_TOP + 0.45), "tape", drop=("+y", "-z"))
    return s


def lid(high):
    s = Shape("lid")
    s.loft([ring(-7.5, z.LID_FOAM + 2), ring(-6, z.LID_BOTTOM), ring(z.RIM, z.LID_BOTTOM), ring(z.RIM, 90), ring(0, 92.5), ring(0, 113.5),
            ring(-4, 117.4)], "shell", first=False)
    s.sheet(ring(-6.7, 0), [], "lid_foam", weight=0.8, place=frame((0, 0, z.LID_FOAM), (1, 0, 0), (0, -1, 0)))
    for v in (-96, -48, 0, 48, 96):
        s.box((-150, v - 8, 116.6), (150, v + 8, z.LID_TOP), "shell", chamfer=1.6, drop=("-z",))
    for side in (-1, 1):
        hinge(s, side * z.HINGE_U, ((-8.4, 8.4),), (80.3, 89.0))
        c = side * z.LATCH_U
        s.box((c - 11, -151.2, 82), (c + 11, -149, 89), "steel", drop=("+y",))
        x0, x1 = sorted((side * (z.HALF_U - 0.8), side * (z.HALF_U + 3)))
        s.box((x0, -104, 98), (x1, 104, 106), "shell", drop=("-x" if side > 0 else "+x",))
    if high:
        for side in (-1, 1):
            for off in (-18, 0, 18):
                rivet(s, side * z.HINGE_U + off, 152.0, 84.4, 1.8, front=False)
        turn = math.radians(3)
        s.box((-48, -11, -0.6), (48, 11, 0.45), "tape", drop=("-z",),
              place=frame((-92, 72, 117.4), (math.cos(turn), math.sin(turn), 0), (-math.sin(turn), math.cos(turn), 0)))
    return s


def latch(side, high):
    s = Shape("latch")
    c = side * z.LATCH_U
    outline = [(-156.2, 54), (-156.2, 92), (-158.4, 98.5), (-156.4, 100.5), (-152.6, 94), (-152.6, 54)][::-1]
    s.loft([[(v, w, u) for v, w in outline] for u in (c - 13, c + 13)], "steel", place=ALONG_U)
    s.loft([[(z.LATCH_V + 3.4 * math.cos(math.pi * k / 4), z.LATCH_W + 3.4 * math.sin(math.pi * k / 4), u)
             for k in range(8)] for u in (c - 17, c + 17)], "steel", place=ALONG_U, sharp=50)
    if high:
        for w in (64, 82):
            rivet(s, c, -156.2, w, 3.2)
    return s


def handle(high):
    s = Shape("handle")
    u, v = z.HANDLE_U, z.HANDLE_V
    path = curve([(-u, v, 58), (-u, v, 44), (-u + 0.6, v, 31), (-u + 8, v, 19.5), (-u + 20, v, 17), (0, v, 17),
                  (u - 20, v, 17), (u - 8, v, 19.5), (u - 0.6, v, 31), (u, v, 44), (u, v, 58)], 7.5)
    s.tube(path, 5.0, 8, "steel", ends=(True, True))
    grip = [(x, v, 17) for x in (-29, -27, -9, 9, 27, 29)]
    s.tube(grip, 7.6, 10, "rubber", ends=(True, True))
    return s
