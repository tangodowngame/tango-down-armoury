import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import magazine
from .frame import P, mm

COLLECTION = "Mag_Window"
WINDOW = (0.40, 0.56)
SPAN = (0.32, 0.86)
FLOOR_X = mm(5.5)
CASE_R = mm(4.75)
CASE = (0.30, 0.96)
COLUMN_X = mm(4.25)
PITCH = mm(9.9)
RING = 6
SAMPLES = 120


def _lines():
    _, front, rear = magazine.profile()
    return (mesh.resample([P(c, r) for c, r in front], SAMPLES),
            mesh.resample([P(c, r) for c, r in rear], SAMPLES))


def _across(f, r, t, u):
    i = min(SAMPLES - 1, max(0, round(t * (SAMPLES - 1))))
    return Vector(f[i]).lerp(Vector(r[i]), u)


def _windows(bm):
    f, r = _lines()
    n = 5
    ts = [SPAN[0] + (SPAN[1] - SPAN[0]) * k / n for k in range(n + 1)]
    outline = [tuple(_across(f, r, t, WINDOW[0])) for t in ts] + \
        [tuple(_across(f, r, t, WINDOW[1])) for t in reversed(ts)]
    slot = mesh.fillet(outline, mm(2.5), segs=1)
    for x0, x1 in ((FLOOR_X, magazine.HALF + mm(3)), (-magazine.HALF - mm(3), -FLOOR_X)):
        mesh.prism(bm, slot, x0, x1)


def _rounds(bm):
    f, r = _lines()
    mid = [(Vector(a) + Vector(b)) / 2 for a, b in zip(f, r)]
    length = sum((b - a).length for a, b in zip(mid, mid[1:]))
    for side, offset in ((1, 0.0), (-1, 0.5)):
        s = PITCH * offset
        while s < length:
            t = s / length
            s += PITCH
            if not SPAN[0] - 0.04 < t < SPAN[1] + 0.04:
                continue
            a, b = _across(f, r, t, CASE[0]), _across(f, r, t, CASE[1])
            axis = (b - a).normalized()
            up = Vector((-axis.y, axis.x))
            rings = []
            for end in (a, b):
                ring = []
                for k in range(RING):
                    ang = 2 * math.pi * k / RING
                    x = side * COLUMN_X + CASE_R * math.cos(ang)
                    q = end + up * (CASE_R * math.sin(ang))
                    ring.append((x, q.x, q.y))
                rings.append(ring)
            mesh.loft(bm, rings, cap=False)


def _body(bm):
    magazine._mag(bm)
    magazine.top_round(bm, segs=10)


def build():
    mag = part("MP5_Mag30Window", COLLECTION, _body,
               ["MP5_MagSteel", "MP5_Brass", "MP5_Gilding"], origin=magazine.ORIGIN)
    mag["rub"] = 0.7
    finish(mag, mm(0.4), segments=1, angle=50, cut=_windows)
    rounds = part("MP5_Mag30WindowRounds", COLLECTION, _rounds, "MP5_Brass",
                  origin=magazine.ORIGIN, parent=mag)
    finish(rounds, mm(0.2), segments=1, angle=70)
