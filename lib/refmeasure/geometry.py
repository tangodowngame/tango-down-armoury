import math

import numpy as np

MARGIN_MM = 25.0
MARGIN_FRACTION = 0.05


def margin(length_mm):
    return max(MARGIN_MM, MARGIN_FRACTION * abs(float(length_mm)))


def distance(p, q):
    return math.hypot(float(q[0]) - float(p[0]), float(q[1]) - float(p[1]))


def point(p):
    return [float(p[0]), float(p[1])]


def scale(a, b, length_mm, checks=()):
    px = distance(a, b)
    if px <= 0:
        raise ValueError("--a and --b are the same point")
    mm_per_px = float(length_mm) / px
    out = []
    for p, q, given in checks:
        d = distance(p, q)
        measured = d * mm_per_px
        residual = measured - float(given)
        m = margin(given)
        out.append({"a": point(p), "b": point(q), "px": round(d, 3), "length_mm": float(given),
                    "measured_mm": round(measured, 2), "residual_mm": round(residual, 2),
                    "margin_mm": round(m, 2), "close_enough": abs(residual) <= m})
    return {"a": point(a), "b": point(b), "px": round(px, 3), "length_mm": float(length_mm),
            "mm_per_px": mm_per_px, "px_per_mm": 1.0 / mm_per_px, "checks": out,
            "all_close_enough": all(c["close_enough"] for c in out)}


def measure(points, mm_per_px):
    if len(points) < 2:
        raise ValueError("give at least two points")
    segments = []
    total = 0.0
    for i in range(len(points) - 1):
        p, q = points[i], points[i + 1]
        d = distance(p, q)
        total += d
        segments.append({"from": point(p), "to": point(q),
                         "dx_px": round(float(q[0]) - float(p[0]), 3),
                         "dy_px": round(float(q[1]) - float(p[1]), 3),
                         "px": round(d, 3), "mm": round(d * mm_per_px, 2)})
    return {"mm_per_px": float(mm_per_px), "segments": segments,
            "total_px": round(total, 3), "total_mm": round(total * mm_per_px, 2)}


def frame_line(reference, size, muzzle, butt, overall, grip, right):
    if muzzle == butt:
        raise ValueError("muzzle and butt are the same column")
    cls = "RightFrame" if right else "Frame"
    w, h = size
    args = [_quote(reference), str(int(w)), str(int(h)), repr(float(muzzle)), repr(float(butt)),
            repr(float(overall)), repr(float(grip[0])), repr(float(grip[1]))]
    return "%s(%s)" % (cls, ", ".join(args))


def _quote(s):
    return '"%s"' % str(s).replace("\\", "\\\\").replace('"', '\\"')


def frame_mm_per_px(muzzle, butt, overall):
    return float(overall) * 1000.0 / abs(float(butt) - float(muzzle))


def sample(rgba, xs, ys, background=(1.0, 1.0, 1.0, 0.0)):
    h, w, ch = rgba.shape
    bg = np.asarray(background[:ch], np.float32)
    p = np.empty((h + 2, w + 2, ch), np.float32)
    p[...] = bg
    p[1:-1, 1:-1] = rgba
    x = np.asarray(xs, np.float64) + 1.0
    y = np.asarray(ys, np.float64) + 1.0
    inside = (x >= 0) & (x <= w + 1) & (y >= 0) & (y <= h + 1)
    x0 = np.clip(np.floor(x), 0, w + 1).astype(np.intp)
    y0 = np.clip(np.floor(y), 0, h + 1).astype(np.intp)
    fx = np.clip(x - x0, 0.0, 1.0)[..., None].astype(np.float32)
    fy = np.clip(y - y0, 0.0, 1.0)[..., None].astype(np.float32)
    x1 = np.minimum(x0 + 1, w + 1)
    y1 = np.minimum(y0 + 1, h + 1)
    top = p[y0, x0] * (1 - fx) + p[y0, x1] * fx
    bottom = p[y1, x0] * (1 - fx) + p[y1, x1] * fx
    out = top * (1 - fy) + bottom * fy
    out[~inside] = bg
    return out


def line_angle(line):
    c0, r0, c1, r1 = (float(v) for v in line)
    if c0 == c1 and r0 == r1:
        raise ValueError("the line's two points are the same")
    theta = math.degrees(math.atan2(r1 - r0, c1 - c0))
    if theta > 90.0:
        theta -= 180.0
    elif theta < -90.0:
        theta += 180.0
    return theta


def level(rgba, line):
    theta = line_angle(line)
    t = math.radians(theta)
    c, s = math.cos(t), math.sin(t)
    h, w = rgba.shape[:2]
    cin = ((w - 1) / 2.0, (h - 1) / 2.0)
    half_w = (abs(c) * w + abs(s) * h) / 2.0
    half_h = (abs(s) * w + abs(c) * h) / 2.0
    W = max(1, int(math.ceil(2 * half_w - 1e-6)))
    H = max(1, int(math.ceil(2 * half_h - 1e-6)))
    cout = ((W - 1) / 2.0, (H - 1) / 2.0)
    X, Y = np.meshgrid(np.arange(W, dtype=np.float64) - cout[0],
                       np.arange(H, dtype=np.float64) - cout[1])
    xs = c * X - s * Y + cin[0]
    ys = s * X + c * Y + cin[1]
    out = sample(rgba, xs, ys)

    def to_out(col, row):
        dx, dy = float(col) - cin[0], float(row) - cin[1]
        return [c * dx + s * dy + cout[0], -s * dx + c * dy + cout[1]]

    return out, {"angle_deg": theta, "size": [W, H], "to_out": to_out}


def sheet_band(rgba, length_mm, muzzle, butt, px_per_mm):
    h, w = rgba.shape[:2]
    span = abs(float(muzzle) - float(butt))
    if span == 0:
        raise ValueError("muzzle and butt are the same column")
    s = float(length_mm) * px_per_mm / span
    d = 1.0 if muzzle > butt else -1.0
    left = (-0.5 - muzzle) * s * d
    right = (w - 0.5 - muzzle) * s * d
    return {"scale": s, "dir": d, "x_min": min(left, right), "x_max": max(left, right),
            "height": max(1, int(math.ceil(h * s - 1e-6)))}


def render_band(rgba, band, muzzle, muzzle_x, width):
    s, d, H = band["scale"], band["dir"], band["height"]
    X, Y = np.meshgrid(np.arange(width, dtype=np.float64), np.arange(H, dtype=np.float64))
    xs = float(muzzle) + (X - muzzle_x) / (s * d)
    ys = (Y + 0.5) / s - 0.5
    return sample(rgba, xs, ys)
