"""The bottlenecked 4.6 x 30 mm round. `base` is the middle of the head's rear face."""
import math

from mathutils import Vector

from weapon_kit import mesh

mm = mesh.mm_

LENGTH, DIAMETER = mm(38.5), mm(8.0)
CASE = ((0.0, 0.0), (0.0, 3.7), (0.3, 4.0), (1.0, 4.0), (1.25, 3.3), (1.95, 3.3), (2.7, 4.0), (23.0, 3.85), (25.6, 2.7), (30.5, 2.68), (30.5, 2.35))
BULLET = ((30.4, 2.32), (32.6, 2.2), (35.4, 1.5), (37.6, 0.65), (38.5, 0.0))
# what shows of a round that lies under others, through a clear wall
LOW_CASE = ((0.0, 4.0), (23.0, 3.85), (25.6, 2.7), (30.4, 2.6))
LOW_BULLET = ((30.4, 2.6), (38.5, 0.0))


def build(bm, base, segs=12, case=0, bullet=1):
    """A whole round, nose towards -Y."""
    for slot, profile in ((case, CASE), (bullet, BULLET)):
        with mesh.material(slot):
            mesh.lathe(bm, [(mm(d), mm(r)) for d, r in profile] + ([(mm(30.5), 0)] if slot == case else []), base, (0, -1, 0), segs)


def half(bm, base, side, segs=2, case=0, bullet=1):
    """The outer half of a round against one wall: `side` is 1 on the left and -1 on the right."""
    base = Vector(base)
    angles = [math.radians(-90 + 180 * k / segs) for k in range(segs + 1)]
    for slot, profile in ((case, LOW_CASE), (bullet, LOW_BULLET)):
        with mesh.material(slot):
            rings = []
            for d, r in profile:
                centre = base + Vector((0, -mm(d), 0))
                if r <= 0:
                    rings.append([bm.verts.new(centre)] * (segs + 1))
                else:
                    rings.append([bm.verts.new(centre + Vector((side * mm(r) * math.cos(a), 0, mm(r) * math.sin(a)))) for a in angles])
            for a, b in zip(rings, rings[1:]):
                for i in range(segs):
                    verts = [a[i], a[i + 1], b[i + 1], b[i]]
                    mesh._face(bm, verts if verts[2] is not verts[3] else verts[:3])
