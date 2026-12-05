from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm, px

FRONT = [(238.5, 95), (235.5, 118), (230, 148), (220, 184), (210, 211), (200, 234), (190, 254),
         (184, 265)]
REAR = [(274, 95), (270, 136), (265, 156), (260, 175), (250, 206), (240, 231), (230, 254),
        (220, 274), (213, 282.5)]
HALF = mm(12)
TOP_ROW = 95
ORIGIN = (0.0, Y(256.5), Z(TOP_ROW))
PLATE_OUT, PLATE_IN, PLATE_OVER = mm(1.6), mm(4.5), mm(1.6)


def _cut(row):
    (ra, rb), (fa, fb) = (REAR[-2], REAR[-1]), (FRONT[-2], FRONT[-1])
    t = (row - ra[1]) / (rb[1] - ra[1])
    rear = (ra[0] + t * (rb[0] - ra[0]), row)
    d = (rb[0] - fb[0], rb[1] - fb[1])
    e = (fb[0] - fa[0], fb[1] - fa[1])
    w = (rear[0] - fa[0], rear[1] - fa[1])
    s = (w[0] * d[1] - w[1] * d[0]) / (e[0] * d[1] - e[1] * d[0])
    front = (fa[0] + s * e[0], fa[1] + s * e[1])
    return front, rear


def _plate(front, rear):
    f, r = Vector(P(*front)), Vector(P(*rear))
    d = (r - f).normalized()
    n = Vector((d.y, -d.x))
    if n.y > 0:
        n = -n
    o, i, v = n * PLATE_OUT, -n * PLATE_IN, d * PLATE_OVER
    return [(*(f - v + o), mm(1.8)), (*(r + v + o), mm(1.8)), (*(r + v + i), mm(1)),
            (*(f - v + i), mm(1))]


def _bottom():
    row = frame.GRIP_ROW - frame.MAG_BOTTOM_Z / px(1)
    for _ in range(6):
        front, rear = _cut(row)
        plate = _plate(front, rear)
        low = min(z for _, z in mesh.fillet(plate, 0.0))
        row -= (frame.MAG_BOTTOM_Z - low) / px(1)
    return front, rear, plate


def profile():
    front, rear, _ = _bottom()
    n = next(i for i, (c, r) in enumerate(FRONT) if r > front[1] - 3)
    m = next(i for i, (c, r) in enumerate(REAR) if r > rear[1] - 3)
    pts = FRONT[:n] + [front, rear] + REAR[m - 1::-1]
    return [P(c, r) for c, r in pts], (FRONT[:n] + [front]), (REAR[:m] + [rear])


def _edge_lines(front, rear, k):
    f = mesh.resample([P(c, r) for c, r in front], k)
    r = mesh.resample([P(c, r) for c, r in rear], k)
    return f, r


def _mag(bm):
    outline, front, rear = profile()
    top = {0, len(outline) - 1}
    n_front = len(front)
    corners = {n_front - 1, n_front}
    pts = [(y, z, mm(2.5) if i in top else mm(3) if i in corners else 0.0)
           for i, (y, z) in enumerate(outline)]
    mesh.slab(bm, pts, -HALF, HALF, mm(2), steps=2, segs=4)
    _, _, plate = _bottom()
    mesh.slab(bm, plate, -HALF - mm(1.3), HALF + mm(1.3), mm(1.2), steps=2)
    f, r = _edge_lines(front, rear, 10)
    for frac in (0.3, 0.64):
        line = [tuple(Vector(a).lerp(Vector(b), frac)) for a, b in zip(f, r)][1:-2]
        rib = mesh.strip(line, mm(3.6))
        for x0, x1 in ((HALF - mm(0.6), HALF + mm(1.3)), (-HALF - mm(1.3), -HALF + mm(0.6))):
            mesh.slab(bm, rib, x0, x1, mm(0.6), steps=1)
    lips(bm)


def lips(bm):
    zt = Z(TOP_ROW)
    lip = mesh.fillet([(Y(249), zt - mm(1)), (Y(272.5), zt - mm(1)), (Y(272.5), zt + mm(3)),
                       (Y(249), zt + mm(2))], mm(1))
    for x0, x1 in ((mm(4.5), mm(10.5)), (-mm(10.5), -mm(4.5))):
        mesh.slab(bm, lip, x0, x1, mm(0.8), steps=1)


def top_round(bm, segs=16):
    base = Y(270.5)
    prof = [(0, 0), (0, mm(4.6)), (mm(0.35), mm(4.95)), (mm(1.1), mm(4.95)), (mm(1.1), mm(4.0)),
            (mm(1.7), mm(4.0)), (mm(2.2), mm(4.85)), (mm(19.15), mm(4.8)), (mm(19.15), mm(4.5)),
            (mm(22.5), mm(4.5)), (mm(25.4), mm(3.9)), (mm(27.6), mm(2.9)), (mm(29.0), mm(1.6)),
            (mm(29.7), 0)]
    mouth = next(i for i, (t, _) in enumerate(prof) if t > mm(19.1)) + 1
    centre = (mm(1.6), base, Z(TOP_ROW) + mm(1.4))
    with mesh.material(1):
        mesh.lathe(bm, prof[:mouth] + [(prof[mouth - 1][0], 0)], centre, (0, -1, 0), segs)
    with mesh.material(2):
        mesh.lathe(bm, [(prof[mouth][0], 0)] + prof[mouth:], centre, (0, -1, 0), segs)


def _all(bm):
    _mag(bm)
    top_round(bm)


def build():
    mag = part("MP5_Mag30", "Mag_30", _all, ["MP5_MagSteel", "MP5_Brass", "MP5_Gilding"],
               origin=ORIGIN)
    mag["rub"] = 0.7
    finish(mag, mm(0.4), segments=2, angle=50)
