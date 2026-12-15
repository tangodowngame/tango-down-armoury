import math

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import mm

COLLECTION = "Torch_Clamp"
LENGTH = mm(132.0)
BEZEL_R = mm(31.75) / 2
BODY_R = mm(25.4) / 2
BAND_Y = (mm(-305.0), mm(-315.0))
BAND_T = mm(2.5)
GAP = mm(0.4)
FRONT_Y = mm(-397.0)
RING_T = mm(2.5)
N = 24
BAND_N = 32
HANDGUARD = ("M4_HandguardTop", "M4_HandguardBottom")


def _handguard_tree():
    import bpy
    vs, ps = [], []
    for name in HANDGUARD:
        ob = bpy.data.objects[name]
        off = len(vs)
        loc = Vector(_world(ob))
        vs += [loc + v.co for v in ob.data.vertices]
        ps += [[off + i for i in p.vertices] for p in ob.data.polygons]
    return BVHTree.FromPolygons(vs, ps)


def _world(ob):
    from weapon_kit.scene import world
    return world(ob)


def _outline(tree, a):
    far = 0.0
    for k in range(5):
        y = BAND_Y[0] + (BAND_Y[1] - BAND_Y[0]) * k / 4
        o = Vector((0.0, y, frame.BORE_Z))
        d = Vector((math.cos(a), 0.0, math.sin(a)))
        hit = tree.ray_cast(o + d * mm(80.0), -d)
        if hit[0] is not None:
            far = max(far, (hit[0] - o).length)
    return far


def _band(bm, tree):
    angles = [2 * math.pi * i / BAND_N for i in range(BAND_N)]
    step = 2 * math.pi / BAND_N
    r_in = [max(_outline(tree, a + step * k / 4) for k in range(-4, 5)) / math.cos(step / 2)
            + GAP for a in angles]
    rings = []
    for y in BAND_Y:
        for dr in (0.0, BAND_T):
            rings.append([(math.cos(a) * (r + dr), y, frame.BORE_Z + math.sin(a) * (r + dr))
                          for a, r in zip(angles, r_in)])
    vs = [[bm.verts.new(p) for p in ring] for ring in rings]
    inner0, outer0, inner1, outer1 = vs
    for a, b, flip in ((outer0, outer1, False), (inner0, inner1, True), (inner0, outer0, False),
                       (inner1, outer1, True)):
        for i in range(BAND_N):
            j = (i + 1) % BAND_N
            q = (a[i], a[j], b[j], b[i])
            mesh._face(bm, q[::-1] if flip else q)
    return r_in[0]


def axis_x(r0, side):
    return side * (r0 + BAND_T + RING_T + BODY_R - mm(0.5))


def _torch(bm, x):
    z = frame.BORE_Z
    tail = FRONT_Y + LENGTH

    def ring(t, r, knurl=None):
        pts = []
        for i in range(N):
            a = 2 * math.pi * (i + (0.5 if knurl == 1 else 0.0)) / N
            rr = r - (mm(0.4) if knurl is not None and i % 2 else 0.0)
            pts.append((x + rr * math.cos(a), tail - t, z + rr * math.sin(a)))
        return pts
    rings = [ring(-mm(3.0), mm(4.5)), ring(0, mm(5.5)), ring(0, BODY_R - mm(0.4)),
             ring(mm(1.0), BODY_R + mm(0.2)), ring(mm(16.0), BODY_R + mm(0.2)),
             ring(mm(17.0), BODY_R - mm(0.3))]
    t, k = mm(19.0), 0
    while t < mm(84.0):
        rings.append(ring(t, BODY_R, knurl=k % 2))
        t += mm(4.0)
        k += 1
    rings += [ring(mm(86.0), BODY_R), ring(mm(97.0), BEZEL_R - mm(0.6)),
              ring(mm(100.0), BEZEL_R - mm(0.6))]
    t, k = mm(102.0), 0
    while t < mm(124.0):
        rings.append(ring(t, BEZEL_R, knurl=k % 2))
        t += mm(4.0)
        k += 1
    rings += [ring(mm(126.0), BEZEL_R), ring(LENGTH - mm(1.0), BEZEL_R - mm(0.3)),
              ring(LENGTH, BEZEL_R - mm(1.4)), ring(LENGTH, mm(13.2)),
              ring(LENGTH - mm(2.5), mm(13.2))]
    mesh.loft(bm, rings)
    with mesh.material(2):
        mesh.lathe(bm, [(0, mm(13.0)), (mm(0.3), 0)], (x, FRONT_Y + mm(2.3), z), (0, -1, 0), N)


def _ring(bm, x, r0, side):
    y0, y1 = BAND_Y
    z = frame.BORE_Z
    mesh.lathe(bm, [(0, BODY_R + mm(0.1)), (0, BODY_R + RING_T), (y0 - y1, BODY_R + RING_T),
                    (y0 - y1, BODY_R + mm(0.1))], (x, y0, z), (0, -1, 0), N, closed=True)
    x0 = side * (r0 + mm(1.0))
    x1 = x - side * BODY_R
    mesh.box(bm, (min(x0, x1), y1, z - mm(5.0)), (max(x0, x1), y0, z + mm(5.0)))
    xm = (x0 + x1) / 2
    mesh.cylinder(bm, (xm, (y0 + y1) / 2, z - mm(5.0)), (xm, (y0 + y1) / 2, z - mm(8.0)),
                  mm(2.6), 8)


def build(side=1):
    tree = _handguard_tree()
    r0 = []
    band = part("M4_TorchClamp", COLLECTION, lambda bm: r0.append(_band(bm, tree)),
                "M4_Anodised", origin=(0.0, (BAND_Y[0] + BAND_Y[1]) / 2, frame.BORE_Z))
    r = _outline(tree, 0.0 if side > 0 else math.pi) + GAP
    x = axis_x(r, side)
    ring = part("M4_TorchRing", COLLECTION, lambda bm: _ring(bm, x, r, side), "M4_Anodised",
                parent=band, origin=(x, (BAND_Y[0] + BAND_Y[1]) / 2, frame.BORE_Z))
    t = part("M4_Torch", COLLECTION, lambda bm: _torch(bm, x),
             ["M4_Anodised", "M4_Rubber", "M4_Lens"], parent=ring,
             origin=(x, FRONT_Y + LENGTH / 2, frame.BORE_Z))
    for ob in (band, ring, t):
        finish(ob, mm(0.3), segments=1, angle=50)
        ob.modifiers.remove(ob.modifiers["Bevel"])
    return band


def tail_y():
    return FRONT_Y + LENGTH
