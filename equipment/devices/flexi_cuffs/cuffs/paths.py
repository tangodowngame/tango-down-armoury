"""The line down the middle of each strap, for each form. Every form uses the same length of strap."""
import math

import numpy as np

from . import sizes as z


def run(path):
    return np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])


def length(path):
    return float(run(path)[-1])


def spline(points, start, end, step=0.25):
    """A smooth curve through the points that sets off along start and arrives along end."""
    p = np.array(points, float)
    t = run(p)
    h, n = np.diff(t), len(p)
    a, b = np.zeros((n, n)), np.zeros((n, p.shape[1]))
    slope = np.diff(p, axis=0) / h[:, None]
    a[0, 0], a[0, 1], b[0] = 2 * h[0], h[0], 6 * (slope[0] - start)
    a[-1, -1], a[-1, -2], b[-1] = 2 * h[-1], h[-1], 6 * (np.array(end) - slope[-1])
    for i in range(1, n - 1):
        a[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * (slope[i] - slope[i - 1])
    m = np.linalg.solve(a, b)
    out = []
    for i in range(n - 1):
        k = max(1, round(h[i] / step))
        s = np.arange(k)[:, None] * h[i] / k
        r = h[i] - s
        out.append((m[i] * r ** 3 + m[i + 1] * s ** 3) / (6 * h[i]) + (p[i] / h[i] - m[i] * h[i] / 6) * r
                   + (p[i + 1] / h[i] - m[i + 1] * h[i] / 6) * s)
    return np.concatenate(out + [p[-1:]])


def join(*parts):
    out = [parts[0]]
    for part in parts[1:]:
        out.append(part[1:] if np.linalg.norm(part[0] - out[-1][-1]) < 1e-6 else part)
    return np.concatenate(out)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def tail(long, bend=0.0):
    """On from the slot, curling back a little the way the loop had bent it; bend is in radians by the end."""
    s = np.linspace(0, long, max(2, int(long / 0.25)))
    turn = bend * (s / long) ** 1.5
    step = np.diff(s)[:, None] * np.stack([np.sin(turn), -np.cos(turn)], 1)[1:]
    return np.concatenate([[[z.SLOT_X, -z.STRAIGHT]], [z.SLOT_X, -z.STRAIGHT] + np.cumsum(step, axis=0)])


def loop(centre, across, along, clear):
    """From the root, round an oval and back through the slot. clear is the angle, each side of the block, that is
    left free for the strap to swing from the block on to the oval."""
    a, b = (across + z.THICK) / 2, (along + z.THICK) / 2
    turn = np.radians(np.arange(clear - 180, 180.1 - clear, 10.0))
    oval = [(centre + a * math.cos(t), b * math.sin(t)) for t in turn]
    down = (0, -1)
    return join(spline([(z.ROOT_X, 1 - z.BLOCK_V / 2), (z.ROOT_X, -z.STRAIGHT), *oval, (z.SLOT_X, z.STRAIGHT)], down, down),
                np.array([(z.SLOT_X, z.STRAIGHT), (z.SLOT_X, -z.STRAIGHT)]))


def lift(path, height):
    """Add w to a flat path; height takes the distance from the root and the whole length."""
    s = run(path)
    return np.column_stack([path, height(s, s[-1])])


OPEN_LOOP = loop(z.OPEN_CENTRE, z.OPEN_BORE, z.OPEN_BORE, 60)
STRAP = length(OPEN_LOOP) + z.OPEN_TAIL


def open_pair():
    ring = length(OPEN_LOOP) - 2 * z.STRAIGHT
    path = join(OPEN_LOOP, tail(z.OPEN_TAIL, 0.04))
    # a loop that hangs free does not lie dead flat
    bow = lambda s, _: 3.2 * np.sin(np.pi * np.clip((s - 4) / (ring - 4), 0, 1)) ** 2
    return lift(path, bow), lift(path, bow)


def closed_pair():
    ring = loop(z.WRIST_CENTRE, z.WRIST_X, z.WRIST_V, 80)
    start = length(ring)

    def drawn(bend, sag, sign):
        return lift(join(ring, tail(STRAP - start, bend)),
                    lambda s, whole: sign * sag * (np.clip(s - start, 0, None) / (whole - start)) ** 2)

    return drawn(0.60, 9.0, -1), drawn(0.42, 5.0, 1)


# The folded bundle: four straps side by side go up from the block, turn over to the right and come down beside it.
GUIDE = spline([(0, 38), (-0.4, 46), (-3.6, 55), (-1.5, 65), (6.25, 69.6), (14.0, 65), (16.1, 55), (12.9, 46), (12.6, 38),
                (15.4, 30), (20.6, 21), (24.4, 12), (25.4, 3), (25.4, -10), (25.4, -45)], (0, 1), (0, -1))
PLACES = {"R": (-1.5, -0.5), "L": (1.5, 0.5)}   # of the half from the root and the half to the slot, in pitches
EYE = 3.1                                       # radius of the bend at the end of each flattened loop


def _beside(offset, upto=None):
    along = np.gradient(GUIDE, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    side = np.column_stack([-along[:, 1], along[:, 0]])
    path = GUIDE + side * np.broadcast_to(offset, len(GUIDE))[:, None]
    return path if upto is None else path[:upto + 1]


def _flat(which, last):
    """A strap flattened into the bundle, its loop ending at the guide's point number last."""
    out, back = (k * z.PITCH for k in PLACES[which])
    sign = 1 if which == "R" else -1
    s = run(GUIDE)
    swell = smooth((s - s[last] + 13) / 13) * (2 * EYE - z.PITCH)
    out_side, back_side = (out, back + swell) if which == "R" else (out + swell, back)
    down, up = _beside(out_side, last), _beside(back_side, last)[::-1]
    a, b = down[-1], up[0]
    ahead = np.array([(a - b)[1], -(a - b)[0]]) / np.linalg.norm(a - b)
    ahead *= 1 if ahead[1] < 0 else -1
    bend = np.radians(np.linspace(0, 180, 40))[:, None]
    eye = (a + b) / 2 + (a - b) / 2 * np.cos(bend) + ahead * EYE * np.sin(bend)

    def lead(x_low, v_low, to):
        """Points that carry a strap from beside the block to its place in the bundle."""
        return [(x_low + (to[0] - x_low) * smooth((v - v_low) / (to[1] - v_low)), v)
                for v in np.linspace(v_low, to[1], 6)]

    r = 2.8
    turn = [(sign * (z.ROOT_X + r - r * math.cos(t)), -z.STRAIGHT - r * math.sin(t))
            for t in np.radians(np.arange(0, 181, 30))]
    first = spline([(sign * z.ROOT_X, 1 - z.BLOCK_V / 2), *turn, (sign * (z.ROOT_X + 2 * r), -4), *lead(sign * (z.ROOT_X + 2 * r), 8, down[0])],
                   (0, -1), (0, 1))
    second = spline([*lead(sign * z.SLOT_X, z.STRAIGHT, up[-1])[::-1], (sign * z.SLOT_X, 0), (sign * z.SLOT_X, -z.STRAIGHT)],
                    (0, -1), (0, -1))
    end = tail(z.OPEN_TAIL, 0.10 if which == "R" else 0.06) * (sign, 1)
    return join(first, down, eye, up, second, end) * (sign, 1)


def folded_pair():
    """Both straps, each drawn the way round of the right-hand one."""
    out = []
    for which in "RL":
        low, high = len(GUIDE) // 2, len(GUIDE) - 1
        while high - low > 1:
            mid = (low + high) // 2
            low, high = (mid, high) if length(_flat(which, mid)) < STRAP else (low, mid)
        path = _flat(which, low)
        out.append(lift(path, lambda s, _: 0.0 * s))
    return out


FORMS = {"open": open_pair, "closed": closed_pair, "folded": folded_pair}


def bends(path):
    """Where a strap bends tightly: (distance from the root, how far it spreads, how tight from 0 to 1)."""
    s = run(path)
    along = np.gradient(path, s, axis=0)
    curl = np.linalg.norm(np.gradient(along, s, axis=0), axis=1)
    hard = np.clip((curl - 0.09) / 0.2, 0, 1)
    out, k = [], 0
    while k < len(s):
        if hard[k] > 0:
            j = k
            while j < len(s) and hard[j] > 0:
                j += 1
            if s[j - 1] - s[k] > 1.5:
                out.append((float(s[k] + s[j - 1]) / 2, float(s[j - 1] - s[k]) / 2, float(hard[k:j].max())))
            k = j
        k += 1
    return out
