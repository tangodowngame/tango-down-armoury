import math
from contextlib import contextmanager

from mathutils import Matrix, Vector

MAT = 0


@contextmanager
def material(index):
    global MAT
    old, MAT = MAT, index
    try:
        yield
    finally:
        MAT = old


@contextmanager
def transformed(bm, matrix):
    before = set(bm.verts)
    yield
    for v in bm.verts:
        if v not in before:
            v.co = matrix @ v.co


def about(point, axis, degrees):
    p = Matrix.Translation(Vector(point))
    return p @ Matrix.Rotation(math.radians(degrees), 4, Vector(axis)) @ p.inverted()


SWAP_XY = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))


def _face(bm, verts):
    f = bm.faces.new(verts)
    f.material_index = MAT
    f.smooth = True
    return f


def prism(bm, profile, x0, x1):
    n = len(profile)
    area = sum(profile[i][0] * profile[(i + 1) % n][1] - profile[(i + 1) % n][0] * profile[i][1]
               for i in range(n))
    if area < 0:
        profile = profile[::-1]
    a = [bm.verts.new((x0, y, z)) for y, z in profile]
    b = [bm.verts.new((x1, y, z)) for y, z in profile]
    _face(bm, a[::-1])
    _face(bm, b)
    for i in range(n):
        j = (i + 1) % n
        _face(bm, (a[i], a[j], b[j], b[i]))
    return a + b


def loft(bm, rings, cap=True):
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for r0, r1 in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            _face(bm, (r0[i], r0[j], r1[j], r1[i]))
    if cap:
        _face(bm, vs[0][::-1])
        _face(bm, vs[-1])
    return vs


def _frame(axis):
    axis = Vector(axis).normalized()
    ref = Vector((1, 0, 0)) if abs(axis.x) < 0.9 else Vector((0, 0, 1))
    u = axis.cross(ref).normalized()
    return axis, u, axis.cross(u)


def cylinder(bm, start, end, r, segs, r_in=None):
    start, end = Vector(start), Vector(end)
    length = (end - start).length
    if r_in is None:
        lathe(bm, [(0, r), (length, r)], start, end - start, segs)
    else:
        lathe(bm, [(0, r_in), (0, r), (length, r), (length, r_in)], start, end - start, segs,
              closed=True)


def lathe(bm, profile, centre, axis, segs, phase=0.0, closed=False):
    centre = Vector(centre)
    axis, u, v = _frame(axis)
    angles = [phase + 2 * math.pi * i / segs for i in range(segs)]
    rings = []
    for t, r in profile:
        c = centre + axis * t
        if r < 1e-9:
            rings.append([bm.verts.new(c)])
        else:
            rings.append([bm.verts.new(c + (u * math.cos(a) + v * math.sin(a)) * r)
                          for a in angles])
    pairs = list(zip(rings, rings[1:]))
    if closed:
        pairs.append((rings[-1], rings[0]))
    for r0, r1 in pairs:
        for i in range(segs):
            j = (i + 1) % segs
            if len(r0) == 1:
                _face(bm, (r0[0], r1[j], r1[i]))
            elif len(r1) == 1:
                _face(bm, (r0[i], r0[j], r1[0]))
            else:
                _face(bm, (r0[i], r0[j], r1[j], r1[i]))
    if not closed:
        if len(rings[0]) > 1:
            _face(bm, rings[0][::-1])
        if len(rings[-1]) > 1:
            _face(bm, rings[-1])
    return rings


def lathe_arc(bm, profile, centre, axis, a0, a1, segs):
    centre = Vector(centre)
    axis, u, v = _frame(axis)
    rings = []
    for k in range(segs + 1):
        a = a0 + (a1 - a0) * k / segs
        d = u * math.cos(a) + v * math.sin(a)
        rings.append([bm.verts.new(centre + axis * t + d * r) for t, r in profile])
    n = len(profile)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            _face(bm, (r0[i], r0[j], r1[j], r1[i]))
    _face(bm, rings[0][::-1])
    _face(bm, rings[-1])


def axis_angle(axis, direction):
    axis, u, v = _frame(axis)
    d = Vector(direction)
    return math.atan2(d.dot(v), d.dot(u))


def sweep(bm, path, r, segs):
    pts = [Vector(p) for p in path]
    t0 = (pts[1] - pts[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    u = t0.cross(ref).normalized()
    rings = []
    for i, p in enumerate(pts):
        d0 = (p - pts[i - 1]).normalized() if i > 0 else None
        d1 = (pts[i + 1] - p).normalized() if i < len(pts) - 1 else None
        t = (d0 + d1).normalized() if d0 and d1 else (d0 or d1)
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        d = d0 or d1
        rings.append([bm.verts.new(p + _mitre(u, v, a, r, t, d))
                      for a in (2 * math.pi * k / segs for k in range(segs))])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            _face(bm, (r0[i], r0[j], r1[j], r1[i]))
    _face(bm, rings[0][::-1])
    _face(bm, rings[-1])


def _mitre(u, v, a, r, t, d):
    p = (u * math.cos(a) + v * math.sin(a)) * r
    lean = (d - t * d.dot(t))
    if lean.length < 1e-9:
        return p
    lean.normalize()
    k = 1.0 / max(0.4, t.dot(d))
    return p + lean * p.dot(lean) * (k - 1.0)


def extrude_y(bm, section, y0, y1):
    a = [bm.verts.new((x, y0, z)) for x, z in section]
    b = [bm.verts.new((x, y1, z)) for x, z in section]
    n = len(section)
    _face(bm, a[::-1])
    _face(bm, b)
    for i in range(n):
        j = (i + 1) % n
        _face(bm, (a[i], a[j], b[j], b[i]))


def radial_block(cx, cz, angle, r0, r1, width):
    ux, uz = math.cos(angle), math.sin(angle)
    tx, tz = -uz, ux
    w = width / 2
    return [(cx + ux * r + tx * s, cz + uz * r + tz * s)
            for r, s in ((r0, -w), (r1, -w), (r1, w), (r0, w))]


def box(bm, lo, hi):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    prism(bm, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], x0, x1)


def strip(points, width):
    pts = [Vector(p) for p in points]
    widths = width if isinstance(width, (list, tuple)) else [width] * len(pts)
    left, right = [], []
    for i, p in enumerate(pts):
        d0 = (p - pts[i - 1]).normalized() if i > 0 else None
        d1 = (pts[i + 1] - p).normalized() if i < len(pts) - 1 else None
        d = (d0 + d1).normalized() if d0 and d1 else (d0 or d1)
        n = Vector((-d.y, d.x))
        scale = 1.0
        if d0 and d1:
            scale = 1.0 / max(0.3, n.dot(Vector((-d0.y, d0.x))))
        left.append(tuple(p + n * (widths[i] / 2 * scale)))
        right.append(tuple(p - n * (widths[i] / 2 * scale)))
    return left + right[::-1]


def area(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1]
                     - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))


def _turn(poly, i, closed):
    n = len(poly)
    if not closed and (i == 0 or i == n - 1):
        return None
    p = Vector(poly[i][:2])
    a, b = p - Vector(poly[i - 1][:2]), Vector(poly[(i + 1) % n][:2]) - p
    if a.length < 1e-9 or b.length < 1e-9:
        return None
    t = math.acos(max(-1.0, min(1.0, a.normalized().dot(b.normalized()))))
    return t if t >= 1e-3 else None


def fillet_steps(poly, segs=3, closed=True):
    out = []
    for i in range(len(poly)):
        t = _turn(poly, i, closed)
        out.append(0 if t is None else max(1, round(segs * t / (math.pi / 2))))
    return out


def fillet(poly, r, segs=3, closed=True, steps=None):
    pts = [Vector(p[:2]) for p in poly]
    radii = [p[2] if len(p) > 2 else r for p in poly]
    n = len(pts)
    out = []
    for i in range(n):
        p = pts[i]
        if not closed and (i == 0 or i == n - 1):
            out.append(tuple(p))
            continue
        prev, nxt = pts[i - 1], pts[(i + 1) % n]
        a, b = p - prev, nxt - p
        la, lb = a.length, b.length
        if la < 1e-9 or lb < 1e-9 or radii[i] <= 0:
            out.append(tuple(p))
            continue
        a, b = a / la, b / lb
        turn = math.acos(max(-1.0, min(1.0, a.dot(b))))
        if turn < 1e-3:
            out.append(tuple(p))
            continue
        half = math.tan(turn / 2)
        t = min(radii[i] * half, 0.49 * la, 0.49 * lb)
        rr = t / half
        s = p - a * t
        side = 1.0 if a.x * b.y - a.y * b.x > 0 else -1.0
        nrm = Vector((-a.y, a.x)) * side
        c = s + nrm * rr
        k = steps[i] if steps else max(1, round(segs * turn / (math.pi / 2)))
        a0 = math.atan2(s.y - c.y, s.x - c.x)
        for j in range(k + 1):
            ang = a0 + side * turn * j / k
            out.append((c.x + rr * math.cos(ang), c.y + rr * math.sin(ang)))
    return out


def offset(poly, d):
    ccw = area(poly) > 0
    pts = [Vector(p) for p in poly]
    n = len(pts)
    out = []
    for i in range(n):
        e0 = (pts[i] - pts[i - 1]).normalized()
        e1 = (pts[(i + 1) % n] - pts[i]).normalized()
        n0, n1 = Vector((-e0.y, e0.x)), Vector((-e1.y, e1.x))
        if not ccw:
            n0, n1 = -n0, -n1
        m = n0 + n1
        m = m.normalized() if m.length > 1e-9 else n0
        out.append(tuple(pts[i] + m * (d / max(0.35, m.dot(n0)))))
    return out


def slab(bm, profile, x0, x1, r, steps=2, segs=3):
    if r <= 0:
        return prism(bm, fillet(profile, 0.0, segs) if len(profile[0]) > 2 else profile, x0, x1)
    r = min(r, (x1 - x0) / 2 * 0.999)
    thetas = [math.pi / 2 * k / steps for k in range(steps + 1)]
    layers = [(x1 - r + r * math.cos(th), r - r * math.sin(th)) for th in thetas]
    layers += [(x0 + r - r * math.cos(th), r - r * math.sin(th)) for th in reversed(thetas)]
    raw = len(profile[0]) > 2
    if raw:
        flat = [p[:2] for p in profile]
        counts = fillet_steps(flat, segs)
        sign = 1.0 if area(flat) > 0 else -1.0
        convex = []
        n = len(flat)
        for i in range(n):
            a, b, c = Vector(flat[i - 1]), Vector(flat[i]), Vector(flat[(i + 1) % n])
            u, v = b - a, c - b
            convex.append((u.x * v.y - u.y * v.x) * sign >= 0)
    rings = []
    for x, ins in layers:
        if raw:
            moved = offset(flat, ins) if ins > 1e-9 else flat
            poly = fillet([(y, z, 0.0 if rad <= 0 else
                            max(rad - ins, mm_(0.1)) if cv else rad + ins)
                           for (y, z), (_, _, rad), cv in zip(moved, profile, convex)],
                          0.0, segs, steps=counts)
        else:
            poly = offset(profile, ins) if ins > 1e-9 else profile
        rings.append([(x, y, z) for y, z in poly])
    loft(bm, rings)


def mm_(n):
    return n / 1000.0


def resample(line, n):
    pts = [Vector(p) for p in line]
    seg = [(b - a).length for a, b in zip(pts, pts[1:])]
    total = sum(seg)
    out = []
    for k in range(n):
        s = total * k / (n - 1)
        i = 0
        while i < len(seg) - 1 and s > seg[i]:
            s -= seg[i]
            i += 1
        f = s / seg[i] if seg[i] > 0 else 0
        out.append(tuple(pts[i].lerp(pts[i + 1], min(1.0, f))))
    return out


def rounded_rect(y, half, z0, z1, r_bottom, r_top, corner=3):
    r_bottom = min(r_bottom, half, (z1 - z0) / 2)
    r_top = min(r_top, half, (z1 - z0) / 2)
    pts = []

    def arc(cx, cz, r, a0, a1):
        for i in range(corner + 1):
            t = math.radians(a0 + (a1 - a0) * i / corner)
            pts.append((cx + r * math.cos(t), y, cz + r * math.sin(t)))

    arc(half - r_bottom, z0 + r_bottom, r_bottom, -90, 0)
    arc(half - r_top, z1 - r_top, r_top, 0, 90)
    arc(-half + r_top, z1 - r_top, r_top, 90, 180)
    arc(-half + r_bottom, z0 + r_bottom, r_bottom, 180, 270)
    return pts


def tris(bm):
    return sum(len(f.verts) - 2 for f in bm.faces)


def flared_cut(bm, profile, x_in, x_out, r, past=mm_(1.0), steps=3, segs=4):
    """Cutter for a hole of (y, z, radius) points sunk from a side face at x_out to x_in, its
    mouth rounded over by r. A corner of radius 0 stays sharp all the way out."""
    side = 1.0 if x_out > x_in else -1.0
    flat = [p[:2] for p in profile]
    counts = fillet_steps(flat, segs)
    layers = [(x_in, 0.0)]
    for k in range(steps, -1, -1):
        a = math.pi / 2 * k / steps
        layers.append((x_out - side * (r - r * math.cos(a)), r - r * math.sin(a)))
    layers.append((x_out + side * past, r))
    rings = []
    for x, out in layers:
        moved = offset(flat, -out) if out > 1e-9 else flat
        poly = fillet([(y, z, p[2] + out if p[2] else 0.0) for (y, z), p in zip(moved, profile)], 0.0, segs,
                      steps=counts)
        rings.append([(x, y, z) for y, z in poly])
    loft(bm, rings)
