"""Where everything lies on the one texture: each strap in three pieces, the band's strip, then the block."""
import math

from . import paths, sizes as z

SIZE, GAP = 1024, 7
WRAP = [z.WIDTH, z.THICK, z.WIDTH, z.THICK]
BAND_LONG = 76.0


class Sheet:
    def __init__(self):
        fifth = paths.STRAP / 5
        self.scale = 6.8                                                # pixels to the millimetre
        self.cuts = [2 * fifth, 4 * fifth]
        self.tall = sum(WRAP) * self.scale
        row = lambda k: GAP + k * (self.tall + GAP)
        half = GAP * 2 + fifth * self.scale
        self.spots = {"R": ((GAP, row(0)), (GAP, row(1)), (GAP, row(4))), "L": ((GAP, row(2)), (GAP, row(3)), (half, row(4)))}
        self.below = row(5)
        self.band_scale = 3.8
        band_tall = 2 * (z.BAND_WIDTH + z.BAND_THICK) * self.band_scale
        self.band_at = (GAP, SIZE - GAP - band_tall)
        self.block_box = (GAP, self.below, SIZE - GAP, SIZE - GAP)

    def strap(self, which, middle, s, side, end):
        """Of a point s along the strap, on one of its four sides and at that side's first or second edge."""
        from .strap import half_width
        piece = sum(middle > c for c in self.cuts)
        x, y = self.spots[which][piece]
        start = [0.0, *self.cuts][piece]
        wide = z.THICK if side % 2 else 2 * float(half_width(min(max(s, 0), paths.STRAP)))
        across = sum(WRAP[:side]) + WRAP[side] / 2 + (wide / 2 if end else -wide / 2)
        return (x + (s - start) * self.scale) / SIZE, (y + across * self.scale) / SIZE

    def band(self, along, across):
        x, y = self.band_at
        return (x + along * self.band_scale) / SIZE, (y + across * self.band_scale) / SIZE

    def band_box(self):
        x, y = self.band_at
        return x, y, x + BAND_LONG * self.band_scale, SIZE - GAP


def pack(boxes, area, keep_out, gap):
    """Fit (width, height) boxes into area, clear of keep_out. Gives the largest scale that fits and the corners."""
    order = sorted(range(len(boxes)), key=lambda i: -max(boxes[i]))

    def cut(free, x0, y0, x1, y1):
        out = []
        for a in free:
            if x0 >= a[2] or x1 <= a[0] or y0 >= a[3] or y1 <= a[1]:
                out.append(a)
                continue
            out += [p for p in ((a[0], a[1], x0, a[3]), (x1, a[1], a[2], a[3]), (a[0], a[1], a[2], y0), (a[0], y1, a[2], a[3]))
                    if p[2] - p[0] > 1 and p[3] - p[1] > 1]
        return [a for i, a in enumerate(out) if not any(
            i != j and b[0] <= a[0] and b[1] <= a[1] and b[2] >= a[2] and b[3] >= a[3] and (a != b or j < i) for j, b in enumerate(out))]

    def fit(scale):
        free = cut([(area[0], area[1], area[2] + gap, area[3] + gap)], keep_out[0], keep_out[1] - gap, keep_out[2] + gap, keep_out[3] + gap)
        spots = {}
        for i in order:
            w, h = (side * scale + gap for side in boxes[i])
            open_to = [a for a in free if a[2] - a[0] >= w and a[3] - a[1] >= h]
            if not open_to:
                return None
            x, y = min((min(a[2] - a[0] - w, a[3] - a[1] - h), a[1], a[0]) for a in open_to)[:0:-1]
            spots[i] = (x, y)
            free = cut(free, x, y, x + w, y + h)
        return spots

    lo, hi = 0.5, 60.0
    for _ in range(30):
        mid = math.sqrt(lo * hi)
        lo, hi = (mid, hi) if fit(mid) else (lo, mid)
    return lo, fit(lo)
