"""The blade, the double guard, the stacked leather grip and the pommel."""
import math
import random

from bomb.shapes import frame, rrect

from . import sizes as z
from .shapes import Part

BLADE_AT = (-2.0, 9.0, 10.0, 12.0, 14.0, 15.0, 16.5, 18.5, 23.0, 92.0, 96.5, 98.5, 100.0, 104.0, 108.0, 112.0, 117.0, 123.0, 130.0,
            137.0, 144.0, 151.0, 157.5, 163.0, 167.5, 171.5, 174.8, z.BLADE)


def _fuller(x):
    first, last, middle, half, deep = z.FULLER
    ends = 8.0
    out = max(0.0, first + ends - x, x - (last - ends)) / ends
    share = math.sqrt(1 - out * out) if out < 1 else 0.0
    if x > last:
        between = (z.swage(x) + z.grind(x)) / 2
        middle = between + (middle - between) * (1 - z.smooth((x - last) / 10))
    return middle, half * share, deep * share


def _side(x, high):
    """One side of the blade at x, from the spine to the edge: h, t and the name of the place."""
    top, edge, flat, line = z.top(x), z.edge(x), z.flat(x), z.grind(x)
    thin = flat * (1 - z.smooth((x - z.CLIP) / 11)) if x > z.CLIP else flat
    middle, half, deep = _fuller(x)
    drop = min(z.BEVEL, 0.34 * (line - edge)) if x > z.PLUNGE[0] else 0.3
    plunge = 1 - max(0.0, min(1.0, (x - z.PLUNGE[0]) / (z.PLUNGE[1] - z.PLUNGE[0])))
    ground = z.SHOULDER * min(1.0, flat / 0.9)
    shoulder = ground + (z.HALF - 0.05 - ground) * plunge ** 2
    keen = 1.85 * (1 - z.smooth((x - 9) / 3))
    knots = [("spine", top, thin), ("swage", z.swage(x), flat)]
    around = [-1, -0.5, 0.5, 1] if not high else [k / 8 for k in range(-8, 9)]
    knots += [("fuller", middle - half * q, flat - deep * (1 - q * q)) for q in around]
    knots += [("grind", line, flat), ("bevel", edge + drop, shoulder), ("edge", edge, keen)]
    return knots


def blade(high):
    s = Part("blade")
    if high:
        at = [-2 + k * 0.5 for k in range(60)] + [28 + k * 1.5 for k in range(42)]
        at += [91 + k * 0.75 for k in range(116)]
    else:
        at = BLADE_AT
    at = [x for x in at if x < z.BLADE] + [z.BLADE]
    sides = [_side(x, high) for x in at]
    count = len(sides[0])
    names = [k[0] for k in sides[0]]
    rings = [[(z.ROOT + x, h, t) for _, h, t in side] + [(z.ROOT + x, h, -t) for _, h, t in reversed(side)] for x, side in zip(at, sides)]
    creases = [i for i, name in enumerate(names) if name in ("spine", "swage", "grind", "bevel", "edge")]
    rims = [i for i, name in enumerate(names) if name == "fuller"]
    creases += [rims[0], rims[-1]]
    creases += [2 * count - 1 - i for i in creases]
    sharpened = {names.index("bevel"), 2 * count - 2 - names.index("bevel")}
    s.skin(rings, "steel", lay=False, sharp=40, creases=creases,
           keys=lambda i, k: "edge" if i in sharpened and at[k] >= 11.9 else "steel")
    _lay_edge(s)
    return s


def _lay_edge(s):
    """The sharpened edge gets a straight strip of texture, so its border runs with the pixels and not across them."""
    slot = s.keys.index("edge")
    for f in s.bm.faces:
        if f.material_index != slot:
            continue
        f[s.laid] = 1
        side = 1 if f.calc_center_median().x > 0 else -1
        for loop in f.loops:
            x, h = loop.vert.co.y * 1000 - z.ROOT, loop.vert.co.z * 1000
            away = min(abs(h - z.edge(x)), z.BEVEL) if abs(loop.vert.co.x) > 1e-6 else 0.0
            loop[s.own].uv = (x + 12 * z.smooth((x - 140) / 38), side * away)


def guard(high):
    s = Part("guard")
    end = z.GUARD_LONG
    ball = 5.0                                       # the ends are half round
    round_ = (0, 30, 58, 80) if not high else range(0, 87, 5)
    ups = [0, 7, 14, 21] if not high else [k * 0.5 for k in range(56)]
    ups += [end - ball + ball * math.sin(math.radians(a)) / math.sin(math.radians(round_[-1])) for a in round_]
    thick = (z.ROOT - z.GUARD_BACK) / 2
    rings = []
    for h in [-h for h in reversed(ups[1:])] + ups:
        far = abs(h) / end
        wide = ball + (9.9 - ball) * math.cos(math.pi / 2 * min(1.0, abs(h) / (end - ball))) ** 1.4
        tip = max(0.0, (abs(h) - (end - ball)) / ball)
        wide *= math.sqrt(1 - 0.97 * tip * tip)
        body = thick * (1 - 0.10 * far) * (1 - 0.45 * tip ** 5)
        corner = min(1.5, 0.75 * wide, 0.75 * body)
        middle = z.ROOT - thick - z.GUARD_BEND * far ** 2.2
        rings.append([(middle + a, h, b) for a, b, _ in rrect(body, wide, corner, 2 if not high else 6)])
    s.skin(rings, "steel", first=True, last=True, lay=False, sharp=50)
    return s


def grip(high):
    """Leather washers pressed on the tang: hard lines between them, and five grooves cut round."""
    s = Part("grip")
    half, deep = z.GROOVE
    sides = 24 if not high else 96
    ends = (z.GRIP_END - 0.9, z.GUARD_BACK + 0.7)
    if high:
        chance = random.Random(4)
        count = round((ends[1] - ends[0]) / z.WASHER)
        pitch = (ends[1] - ends[0]) / count
        proud = [chance.uniform(-0.07, 0.07) for _ in range(count)]
        at = [ends[0] + k * 0.2 for k in range(int((ends[1] - ends[0]) / 0.2) + 1)]
    else:
        at = sorted([*ends, *(g + d for g in z.GROOVES for d in (-half, 0, half))])
    rings = []
    for x in at:
        a, b = z.grip(max(z.GRIP_END, min(z.GUARD_BACK, x)))
        near = min(abs(x - g) for g in z.GROOVES)
        if high:
            off = deep * math.sqrt(max(0.0, 1 - (near / half) ** 2)) if near < half else 0.0
            off += 0.22 * math.exp(-((near - half - 0.25) / 0.45) ** 2)
            k = min(count - 1, int((x - ends[0]) / pitch))
            seam = min((x - ends[0]) - k * pitch, (k + 1) * pitch - (x - ends[0]))
            off += 0.13 * math.exp(-(seam / 0.16) ** 2) - proud[k]
        else:
            off = deep if near < half / 2 else 0.0
        rings.append([(x, *z.oval(a - off, b - off, 2 * math.pi * i / sides - math.pi / 2)) for i in range(sides)])
    s.skin(rings, "washers", sharp=80)
    return s


def pommel(high):
    s = Part("pommel")
    r, front, back = z.POMMEL_R, z.GRIP_END, z.POMMEL_END
    # the lathe climbs from the flat end of the pommel towards the grip
    place = frame((back, 0, 0), (0, 1, 0), (0, 0, 1))
    long = front - back
    if high:
        round_ = [(r - 1.3 + 1.3 * math.sin(a), 1.3 - 1.3 * math.cos(a)) for a in (math.pi / 2 * k / 8 for k in range(9))]
        profile = [(0, -0.05), (2.3, 0.0), (3.1, 0.35), (3.4, 0.6), (4.0, 0.6), (4.35, 0.12), (4.6, 0.0), (9, 0.0), *round_]
        profile += [(a, long - b) for a, b in reversed(round_)] + [(8, long)]
    else:
        profile = [(0, 0), (r - 1.2, 0), (r, 1.2), (r, long - 1.2), (r - 1.2, long), (8, long)]
    s.turned(profile, 34 if not high else 136, "steel", place, sharp=50 if not high else 35)
    return s
