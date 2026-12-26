"""The goggles, drawn along the wearer's sight from the point between the eyes."""
import math

from mathutils import Matrix, Vector

from . import sizes as S
from .shapes import Solid, facing, rrect

FORWARD, BACK, RIGHT = (0, 1, 0), (0, -1, 0), (1, 0, 0)

# how far forward: half width, half height, corner, middle height
BODY = ((42.0, 67.0, 29.0, 13.5, 0.0), (44.4, 69.0, 31.0, 15.0, 0.0), (56.0, 69.0, 32.0, 16.0, 0.5),
        (71.0, 68.0, 33.0, 17.0, 1.0), (83.0, 60.0, 32.5, 19.0, 0.0), (96.0, 45.0, 32.0, 22.0, -4.0),
        (107.0, 32.5, 29.5, 24.0, -10.0), (114.0, 21.0, 20.5, 19.0, -12.0))
RIBS = [56.0 + 5.0 * k for k in range(5)]
NOTCH_HALF, NOTCH_UP, NOTCH_DEEP = 24.0, 15.0, 70.0


def _section(y, hi, rib=0.0):
    hx, hz, r, zc = S.smooth(BODY, y)
    ring = rrect(hx, hz, min(r, hx - 0.01, hz - 0.01), 12 if hi else 5, 0.0, (0.0, zc), 15 if hi else 5)
    out = []
    for x, z, _ in ring:
        if rib:
            side = min(1.0, max(0.0, (abs(x) - hx + 14.0) / 10.0))
            low = min(1.0, max(0.0, (zc - hz + 10.0 - z) / 6.0))
            grow = rib * max(side, low)
            x, z = x * (1 + grow / hx), zc + (z - zc) * (1 + grow / hz)
        if z < zc and abs(x) < NOTCH_HALF and y < NOTCH_DEEP:
            t = (y - S.BODY_BACK) / (NOTCH_DEEP - S.BODY_BACK)
            z += NOTCH_UP * math.cos(math.pi / 2 * x / NOTCH_HALF) ** 2 * (1 - t) ** 1.5
        # facing back, X runs the other way round
        out.append((-x, y, z))
    return out


def housing(hi):
    s = Solid("housing", hi)
    rows = [(y, 0.0) for y in (42.0, 44.4, 51.0, 63.0, 72.0, 80.0, 88.0, 96.0, 103.0, 109.0, 114.0)]
    if hi:
        rows = [(42.0, 0), (42.6, 0), (43.4, 0), (44.4, 0), (47.0, 0), (49.4, 0), (49.7, -0.9), (50.7, -0.9), (51.0, 0)]
        for y in RIBS:
            rows += [(y - 2.0 + 0.4 * k, 1.1 * min(1.0, 1.35 * math.sin(math.pi * k / 10) ** 2)) for k in range(11)]
        rows += [(78.5 + 1.5 * k, 0.0) for k in range(24)]
    s.loft([_section(y, hi, rib) for y, rib in rows], "body", caps=(True, False), soft=0, seam=(12 if hi else 5) * 2 + 8,
           split=180 if hi else 40)
    if hi:
        for sx in (-1, 1):
            for z in (-19.6, 19.6):
                s.screw(2.3, 0.9, facing((sx * 57.0, 42.0, z), BACK), key="screw")
    return s


def rail(hi):
    """The plate across the back, the two carriages that slide on it, and a tab on each."""
    s = Solid("rail", hi)
    n = 8 if hi else 3
    face = facing((0, 0, 0), BACK)
    s.loft([rrect(63.5, 13.0, 4.0, n, -z) for z in (43.0, 38.6)], "body", caps=(False, True), place=face, soft=0.6, plain=0.6)
    for sx in (-1, 1):
        at = facing((sx * S.EYE_HALF, 0, 0), BACK)
        s.loft([rrect(20.5, 19.0, 7.0, n, -z) for z in (42.5, 34.5)], "body", caps=(False, True), place=at, soft=0.8, plain=0.8, weight=1.1)
        s.loft([rrect(7.0, 4.5, 1.5, n if hi else 2, -z, (0.0, 21.5)) for z in (41.0, 33.0)], "knob", place=at, soft=0.6, plain=0.0)
        if hi:
            for k in range(-2, 3):
                s.block((k * 2.4 - 0.6, 20.0, -33.5), (k * 2.4 + 0.6, 26.4, -32.4), "knob", place=at, soft=0.3)
            for k in range(4):
                s.strip(0.6, 5.0 if k % 2 == 0 else 3.2, "white",
                        facing((sx * (54.8 + 2.1 * k), 38.58, -3.0 if k % 2 == 0 else -2.1), BACK))
    return s


def eyepiece(hi):
    """The tubes and the ribbed focus rings, which the rubber cups sit on."""
    s = Solid("eyepieces", hi)
    n = s.seg(24)
    for sx in (-1, 1):
        at = facing((sx * S.EYE_HALF, 0, 0), BACK)
        s.lathe([(15.5, -36.0), (15.5, -32.0)], n, "body", at, soft=0)
        ribs = 30
        wave = (lambda t, r, z: 1.0 - 0.032 * (0.5 + 0.5 * math.tanh(4 * math.cos(2 * math.pi * ribs * t)))
                if r > 18.0 and -33.0 < z < -27.0 else 1.0) if hi else None
        s.lathe([(18.0, -33.4), (18.6, -32.8), (18.6, -27.4), (18.0, -26.8), (14.5, -26.8)],
                360 if hi else n, "ring", at, wave=wave, soft=0, weight=1.1)
        s.lathe([(15.2, -23.6), (13.6, -23.4), (13.0, -26.5)], n, "ring", at, soft=0, weight=0.8)
    return s


def eyecup(side, hi):
    s = Solid("eyecup_%s" % ("left" if side < 0 else "right"), hi)
    profile = [(16.4, -27.4), (17.7, -26.6), (17.6, -24.4), (16.8, -23.2), (18.0, -20.4), (19.6, -17.0), (19.2, -16.2), (18.4, -16.4),
               (15.0, -23.8)]
    if hi:
        fine = []
        for k in range(len(profile) - 1):
            p0, p1, p2, p3 = (Vector(profile[min(max(j, 0), len(profile) - 1)]) for j in (k - 1, k, k + 1, k + 2))
            for i in range(4):
                t = i / 4
                fine.append(tuple(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                         + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)))
        profile = fine + [profile[-1]]
    s.lathe(profile, s.seg(24), "rubber", facing((side * S.EYE_HALF, 0, 0), BACK), soft=0, split=60)
    return s


def barrel(hi):
    """The tube, the fixed barrel inside the focus ring and the bezel round the objective."""
    s = Solid("barrel", hi)
    at, n = facing((0, 0, S.LENS_Z), FORWARD), s.seg(36)
    tube = [(26.0, 104.0), (26.0, 121.6), (23.5, 122.0)]
    if hi:
        tube = [(26.0, 104.0)]
        for y in (114.5, 117.7, 120.9 - 0.6):
            tube += [(26.0, y - 1.4), (27.0, y - 0.9), (27.0, y + 0.3), (26.0, y + 0.8)]
        tube += [(25.0, 122.0), (23.5, 122.0)]
    s.lathe(tube, n, "body", at, soft=0, plain=0)
    s.lathe([(24.0, 121.0), (24.0, 151.5)], n, "ring", at, soft=0, weight=0.35)
    s.lathe([(24.0, 151.0), (27.0, 151.0), (27.0, 164.0), (25.6, S.FRONT), (23.6, S.FRONT), (21.6, 158.0)], n, "bezel", at,
            soft=0.3, weight=1.1)
    return s


def focus_ring(hi):
    s = Solid("focus_ring", hi)
    at, n = facing((0, 0, S.LENS_Z), FORWARD), s.seg(36)
    s.lathe([(23.4, 123.2), (26.6, 123.2), (26.6, 148.8), (25.6, 149.8), (23.4, 149.8)], n, "ring", at, soft=0.3)
    count = 24
    for k in range(count):
        turn = at @ Matrix.Rotation(2 * math.pi * (k + 0.5) / count, 4, "Z")
        s.loft([[(26.0, -1.75, z), (28.0, -1.15, z), (28.0, 1.15, z), (26.0, 1.75, z)] for z in (126.6, 146.4)], "ring",
               place=turn, skip=(3,), soft=0.4, weight=0.9)
    if hi:
        s.strip(0.9, 3.0, "white", facing((0, 125.3, S.LENS_Z + 26.75), (0, 0, 1), FORWARD))
    return s


def lamp(hi):
    """The housing of the infra-red lamp, beside the lens."""
    s = Solid("lamp", hi)
    at = facing((S.LAMP[0], 0, S.LAMP[1]), FORWARD)
    s.lathe([(8.6, 82.0), (8.6, 116.0), (7.6, 118.0), (7.6, 131.3), (5.9, 131.3), (5.2, 129.0)], s.seg(18), "body", at, soft=0)
    return s


def switch_boss(hi):
    s = Solid("switch_boss", hi)
    at = facing((S.SWITCH[0], 0, S.SWITCH[1]), FORWARD)
    s.lathe([(17.0, 74.0), (17.0, 104.9), (16.4, 105.5), (8.0, 105.5)], s.seg(26), "body", at, soft=0, weight=1.35)
    if hi:
        for text, angle in (("OFF", 125.0), ("ON", 90.0), ("IR", 55.0)):
            a = math.radians(angle)
            at_text = Vector((S.SWITCH[0] - 13.9 * math.cos(a), 105.56, S.SWITCH[1] + 13.9 * math.sin(a)))
            s.words(text, 4.2, "white", facing(at_text, FORWARD, (-math.cos(a), 0, math.sin(a))))
    return s


def switch(hi):
    """A knob with a bar across it, pointing at OFF."""
    s = Solid("switch", hi)
    a = math.radians(125.0)
    at = facing((S.SWITCH[0], 0, S.SWITCH[1]), FORWARD, (-math.cos(a), 0, math.sin(a)))
    ribs = 20
    wave = (lambda t, r, z: 1.0 - 0.05 * (0.5 + 0.5 * math.tanh(3 * math.cos(2 * math.pi * ribs * t))) if r > 10.2 else 1.0) if hi else None
    s.lathe([(8.5, 106.7), (10.4, 106.7), (10.4, 111.0), (9.6, 112.0), (0, 112.0)], 200 if hi else 20, "knob", at, wave=wave, soft=0)
    s.loft([rrect(3.1, 9.0, 2.6, 6 if hi else 2, z) for z in (110.0, 118.5)], "knob", caps=(False, True), place=at, soft=0.7, plain=0.7)
    if hi:
        s.strip(1.2, 6.0, "white", at @ Matrix.Translation((0, 5.0, 118.56)))
    return s


def battery(hi):
    s = Solid("battery", hi)
    at = facing((0, *S.BATTERY), RIGHT)
    s.lathe([(15.6, 26.0), (15.6, 65.6), (16.6, 66.6), (16.6, 70.6), (12.0, 70.6)], s.seg(24), "body", at, soft=0)
    return s


def battery_cap(hi):
    s = Solid("battery_cap", hi)
    at, ribs = facing((0, *S.BATTERY), RIGHT), 28
    wave = (lambda t, r, z: 1.0 - 0.035 * (0.5 + 0.5 * math.tanh(4 * math.cos(2 * math.pi * ribs * t)))
            if r > 15.4 and 73.0 < z < 82.0 else 1.0) if hi else None
    rows = [(12.5, 71.9), (15.8, 71.9), (15.8, 82.6), (14.4, 83.7), (0, 83.9)]
    if hi:
        rows = [(12.5, 71.9), (15.8, 71.9), (15.8, 73.2), (15.8, 73.6), (15.8, 81.4), (15.8, 81.9), (15.5, 82.8), (15.1, 83.3), (14.4, 83.7),
                (11.8, 83.9), (11.2, 83.7), (10.0, 82.8), (0, 82.7)]
    s.lathe(rows, 336 if hi else 24, "knob", at, wave=wave, soft=0, weight=1.25)
    s.loft([rrect(10.9, 2.4, 1.2, 5 if hi else 1, z) for z in (82.0, 86.0)], "knob", caps=(False, True), place=at, soft=0.6, plain=0.6)
    if hi:
        for w, h, up in ((3.9, 1.0, 6.6), (1.0, 1.45, 7.82), (1.0, 1.45, 5.38)):
            s.strip(w, h, "white", at @ Matrix.Translation((0, up, 82.8)))
    return s


def latch(hi):
    """The foot on top, a rail wider at its head, and the plunger that locks it in the shoe."""
    s = Solid("latch", hi)
    s.loft([rrect(half, deep, 4.0, 5 if hi else 2, z, (0.0, mid)) for half, deep, z, mid in
            ((17.0, 21.0, 24.0, 84.0), (14.5, 18.5, 35.5, 84.0), (11.0, 16.4, 39.0, 85.0), (11.0, 16.4, 45.9, 85.0))], "body", caps=(False, False), soft=0)
    s.block((-15, 67.0, 45.4), (15, 103.0, 53.8), "metal", soft=0.6, plain=0.6)
    s.lathe([(4.2, 52.0), (4.2, 60.4), (3.4, 61.0), (0, 61.0)], s.seg(12), "screw", facing((0, 92.0, 0), (0, 0, 1), FORWARD), soft=0, weight=1.2)
    return s


def label(hi):
    """A plain plate on top, to the left of the latch, read from behind."""
    s = Solid("label", hi)
    at = facing((-36.5, 57.5, 33.0), (0, 0, 1), FORWARD)
    s.loft([rrect(17.0, 8.5, 1.2, 4 if hi else 1, z) for z in (-1.0, 1.2)], "label", caps=(False, True), place=at, soft=0.2, weight=1.5)
    if hi:
        for text, size, up in (("NIGHT VISION GOGGLES", 2.7, 5.2), ("HELMET MOUNT  TYPE 7", 2.4, 1.3), ("BATTERY 3 V  2 X AA", 2.4, -2.2),
                               ("DO NOT EXPOSE TO SUN", 2.4, -5.7)):
            s.words(text, size, "ink", at @ Matrix.Translation((0, up, 1.26)))
    return s


def lenses(kind):
    """(centre, facing, radius, how far the middle stands out, corner of the glass picture) for each glass."""
    if kind == "front":
        return [((0, 159.5, S.LENS_Z), FORWARD, 21.9, 2.8, 32, (0, 1)), ((S.LAMP[0], 129.6, S.LAMP[1]), FORWARD, 5.4, 0.4, 14, (1, 1))]
    return [((sx * S.EYE_HALF, 23.0, 0), BACK, 14.0, 23.0 - S.EYE_RELIEF, 24, (0 if sx < 0 else 1, 0)) for sx in (-1, 1)]
