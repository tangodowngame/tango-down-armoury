import numpy as np

from .extents import stations

GLYPHS = {
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111",
    "3": "111001111001111", "4": "101101111001001", "5": "111100111001111",
    "6": "111100111101111", "7": "111001001001001", "8": "111101111101111",
    "9": "111101111001111", "-": "000000111000000", ".": "000000000000010",
    " ": "000000000000000",
}
INK = (0.0, 0.0, 0.0)
MAJOR = (0.9, 0.05, 0.05)
MINOR = (0.2, 0.7, 1.0)
OUTLINE = (1.0, 0.1, 0.0)
BOUNDS = (0.1, 0.75, 0.1)
MEASURE = (0.85, 0.0, 0.85)
PAPER = (1.0, 1.0, 1.0)


def glyph(ch):
    return np.array([c == "1" for c in GLYPHS[ch]], bool).reshape(5, 3)


def text_mask(s, scale=2):
    s = str(s)
    if not s:
        return np.zeros((5 * scale, 0), bool)
    parts = []
    for i, ch in enumerate(s):
        if i:
            parts.append(np.zeros((5, 1), bool))
        parts.append(glyph(ch))
    m = np.concatenate(parts, axis=1)
    return np.repeat(np.repeat(m, scale, axis=0), scale, axis=1)


def text_size(s, scale=2):
    m = text_mask(s, scale)
    return m.shape[1], m.shape[0]


def paint(canvas, mask, x, y, colour):
    h, w = mask.shape
    x, y = int(x), int(y)
    cx0, cy0 = max(0, x), max(0, y)
    cx1, cy1 = min(canvas.shape[1], x + w), min(canvas.shape[0], y + h)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    sub = mask[cy0 - y:cy1 - y, cx0 - x:cx1 - x]
    canvas[cy0:cy1, cx0:cx1][sub] = colour


def text(canvas, s, x, y, colour=INK, scale=2):
    paint(canvas, text_mask(s, scale), x, y, colour)


def fill(canvas, x0, y0, x1, y1, colour):
    canvas[max(0, int(y0)):max(0, int(y1) + 1), max(0, int(x0)):max(0, int(x1) + 1)] = colour


def line(canvas, x0, y0, x1, y1, colour, width=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    xs = np.rint(np.linspace(x0, x1, n)).astype(int)
    ys = np.rint(np.linspace(y0, y1, n)).astype(int)
    h, w = canvas.shape[:2]
    r = width // 2
    for dy in range(-r, width - r):
        for dx in range(-r, width - r):
            X, Y = xs + dx, ys + dy
            ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h)
            canvas[Y[ok], X[ok]] = colour


def rect(canvas, x0, y0, x1, y1, colour, width=1):
    line(canvas, x0, y0, x1, y0, colour, width)
    line(canvas, x1, y0, x1, y1, colour, width)
    line(canvas, x1, y1, x0, y1, colour, width)
    line(canvas, x0, y1, x0, y0, colour, width)


def enlarge(a, zoom):
    return np.repeat(np.repeat(a, zoom, axis=0), zoom, axis=1)


def grid(rgb, box, zoom=4, minor=10, every=5, scale=2, overlays=()):
    x0, y0, x1, y1 = box
    major = minor * every
    big = enlarge(rgb[y0:y1, x0:x1, :3], zoom).astype(np.float32)
    for mask, colour, weight in overlays:
        m = enlarge(mask[y0:y1, x0:x1], zoom)
        big[m] = big[m] * (1.0 - weight) + np.asarray(colour, np.float32) * weight
    H, W = big.shape[:2]
    tick = 2 * scale
    gap = scale
    col_lines = list(stations(x0, x1 - 1, minor))
    row_lines = list(stations(y0, y1 - 1, minor))
    row_labels = [r for r in row_lines if r % major == 0]
    label_w = max([text_size(r, scale)[0] for r in row_labels] + [text_size(y1, scale)[0]])
    ml = label_w + gap * 2 + tick
    mt = 5 * scale + gap * 2 + tick
    canvas = np.ones((H + mt, W + ml, 3), np.float32)
    canvas[mt:, ml:] = big
    labels = []
    last = -10 ** 9
    for c in col_lines:
        X = ml + (c - x0) * zoom
        if c % major:
            canvas[mt:, X] = canvas[mt:, X] * 0.5 + np.asarray(MINOR) * 0.5
            continue
        canvas[mt - tick:, X] = MAJOR
        w, h = text_size(c, scale)
        lx = min(max(ml, X - w // 2), canvas.shape[1] - w)
        if lx > last + 2 * scale:
            text(canvas, c, lx, gap, INK, scale)
            labels.append({"axis": "col", "value": c, "x": lx, "y": gap, "line": X})
            last = lx + w
    last = -10 ** 9
    for r in row_lines:
        Y = mt + (r - y0) * zoom
        if r % major:
            canvas[Y, ml:] = canvas[Y, ml:] * 0.5 + np.asarray(MINOR) * 0.5
            continue
        canvas[Y, ml - tick:] = MAJOR
        w, h = text_size(r, scale)
        ly = min(max(mt, Y - h // 2), canvas.shape[0] - h)
        if ly > last + scale:
            lx = ml - tick - gap - w
            text(canvas, r, lx, ly, INK, scale)
            labels.append({"axis": "row", "value": r, "x": lx, "y": ly, "line": Y})
            last = ly + h
    meta = {"box": [x0, y0, x1, y1], "zoom": zoom, "minor": minor, "major": major,
            "origin": [ml, mt], "size": [canvas.shape[1], canvas.shape[0]], "labels": labels}
    return canvas, meta


def to_canvas(meta, col, row):
    x0, y0 = meta["box"][:2]
    z = meta["zoom"]
    ml, mt = meta["origin"]
    return ml + (col - x0) * z + z // 2, mt + (row - y0) * z + z // 2
