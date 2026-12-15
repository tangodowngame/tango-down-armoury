import math

from mathutils import Vector

from weapon_kit import mesh


def along(line, y):
    pts = sorted(line)
    if y <= pts[0][0]:
        return pts[0][1]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0) if y1 > y0 else z1
    return pts[-1][1]


def section_loft(bm, top, bottom, half, ys, r_bottom, r_top, corner=3):
    def value(v, y):
        return v(y) if callable(v) else v
    rings = [mesh.rounded_rect(y, value(half, y), along(bottom, y), along(top, y),
                               value(r_bottom, y), value(r_top, y), corner) for y in ys]
    mesh.loft(bm, rings)


def profiled_ring(y, half, z0, z1, top, middle, bottom, depths, spans):
    d_top, d_bottom = depths if isinstance(depths[0], (tuple, list)) else (depths, depths)
    dt = [v / 1000.0 for v in d_top]
    db = [v / 1000.0 for v in d_bottom]
    lo, hi = z0 + db[-1], z1 - dt[-1]
    assert hi > lo, "a section %.1f mm high is too low for its caps" % ((z1 - z0) * 1000)
    side = ([(f * half, z0 + dd) for dd, f in zip(db, bottom)]
            + [(f * half, lo + (hi - lo) * s) for s, f in zip(spans, middle)]
            + [(f * half, z1 - dd) for dd, f in reversed(list(zip(dt, top)))])
    pts = [(0.0, y, z0)] + [(x, y, z) for x, z in side] + [(0.0, y, z1)]
    pts += [(-x, y, z) for x, z in reversed(side)]
    return pts


def profiled_loft(bm, top, bottom, ys, section):
    rings = [profiled_ring(y, *_split(section(y), along(bottom, y), along(top, y)))
             for y in ys]
    mesh.loft(bm, rings)


def _split(s, z0, z1):
    half, top, middle, bottom, depths, spans = s
    return half, z0, z1, top, middle, bottom, depths, spans


def profiled_butt_plate(bm, y_front, y_rear, z0, z1, s, hollow, rings=4):
    half, top, middle, bottom, depths, spans = s
    ring = profiled_ring(0.0, half, z0, z1, top, middle, bottom, depths, spans)
    zc = (z0 + z1) / 2
    out = [[(x, y_front, z) for x, _, z in ring], [(x, y_rear, z) for x, _, z in ring]]
    for i in range(1, rings + 1):
        k = 1.0 - 0.9 * i / rings
        depth = hollow * (1 - k * k)
        out.append([(x * k, y_rear - depth, zc + (z - zc) * k) for x, _, z in ring])
    mesh.loft(bm, out)


def stations(y0, y1, n):
    return [y0 + (y1 - y0) * i / (n - 1) for i in range(n)]


def groove(bm, y0, y1, z, half, depth, r, segs=32):
    for s in (1, -1):
        a = Vector((s * (half(y0) + r - depth), y0, z))
        b = Vector((s * (half(y1) + r - depth), y1, z))
        axis = b - a
        n = axis.length
        ends = [(r * (1 - math.cos(a)), r * math.sin(a))
                for a in (math.radians(d) for d in (0, 30, 55, 75, 90))]
        profile = ends + [(n - t, rr) for t, rr in reversed(ends)]
        mesh.lathe(bm, profile, tuple(a), tuple(axis.normalized()), segs)


def notches(bm, spans, z_edge, depth, half=0.04, up=True):
    for y0, y1 in spans:
        lo, hi = sorted((y0, y1))
        z0, z1 = (z_edge - 0.002, z_edge + depth) if up else (z_edge - depth, z_edge + 0.002)
        mesh.box(bm, (-half, lo, z0), (half, hi, z1))
