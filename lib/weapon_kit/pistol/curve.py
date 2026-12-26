"""Smooth outlines through points traced from a picture. Points are (column, row, any other values)."""
import math


def _chords(pts):
    out = [0.0]
    for a, b in zip(pts, pts[1:]):
        out.append(out[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    return out


def _through(ts, vs, t):
    """The value at t of the polynomial through a few (t, value) pairs."""
    return sum(v * math.prod((t - u) / (s - u) for u in ts if u != s) for s, v in zip(ts, vs))


def fair(pts, loose=0.4, rounds=12):
    """Takes the tremor out of a trace: each point drifts to where its neighbours expect it, by no
    more than `loose` of a pixel. The two ends stay."""
    now = [tuple(p) for p in pts]
    for _ in range(rounds):
        at = _chords(now)
        moved = list(now)
        for i in range(1, len(now) - 1):
            near = [k for k in range(i - 2, i + 3) if k != i and 0 <= k < len(now)]
            xy = [now[i][v] + 0.3 * (_through([at[k] for k in near], [now[k][v] for k in near], at[i]) - now[i][v]) for v in (0, 1)]
            dx, dy = xy[0] - pts[i][0], xy[1] - pts[i][1]
            k = min(1.0, loose / max(math.hypot(dx, dy), 1e-9))
            moved[i] = (pts[i][0] + dx * k, pts[i][1] + dy * k, *pts[i][2:])
        now = moved
    return now


def _dense(pts, steps=24):
    """A cubic through every point, each value on its own, spaced by the distance between points."""
    at = _chords(pts)
    n = len(pts)

    def slope(i, v):
        if i in (0, n - 1):
            j = 1 if i == 0 else n - 1
            return (pts[j][v] - pts[j - 1][v]) / (at[j] - at[j - 1])
        a, b = at[i] - at[i - 1], at[i + 1] - at[i]
        return ((pts[i][v] - pts[i - 1][v]) / a * b + (pts[i + 1][v] - pts[i][v]) / b * a) / (a + b)
    out = []
    for i in range(n - 1):
        h = at[i + 1] - at[i]
        for s in range(steps):
            t = s / steps
            out.append(tuple(pts[i][v] * (1 + 2 * t) * (1 - t) ** 2 + slope(i, v) * h * t * (1 - t) ** 2 + pts[i + 1][v] * t * t * (3 - 2 * t)
                             - slope(i + 1, v) * h * t * t * (1 - t) for v in range(len(pts[0]))))
    return out + [tuple(pts[-1])]


def curve(pts, sag=0.08, loose=0.4):
    """A smooth line through traced points, with its new points close together where it bends and far
    apart where it runs straight: each straight piece strays about `sag` of a pixel from the curve."""
    line = _dense(fair(pts, loose))
    need = [0.0]
    for i in range(1, len(line)):
        step = math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1])
        a, b, c = line[i - 1], line[i], line[min(i + 1, len(line) - 1)]
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        turn = abs(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))
        need.append(need[-1] + math.sqrt(turn * step / (8 * sag)) + step / 60)
    count = max(1, math.ceil(need[-1]))
    out, i = [], 0
    for k in range(count + 1):
        want = need[-1] * k / count
        while i < len(need) - 2 and need[i + 1] < want:
            i += 1
        t = min(1.0, max(0.0, (want - need[i]) / max(need[i + 1] - need[i], 1e-12)))
        out.append(tuple(round(p + (q - p) * t, 4) for p, q in zip(line[i], line[i + 1])))
    return out
