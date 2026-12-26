"""The RPK's two 7.62x39 magazines: the 40-round steel box and the 75-round drum. Their top ends are
the 30-round magazine's, so they fit every well that one fits, from the same origin."""
import math

from mathutils import Vector

from weapon_kit import mesh

from . import ak, ak762

mm = mesh.mm_

BOX, DRUM = "Mag_AK762_40", "Mag_AK762_Drum"
PROUD = ak762.PROUD
LENGTH = mm(254.0)

LONG = ak.Variant(
    "rpk40",
    ribs=[ak.Rib(mm(d), mm(14.0), mm(223.0), mm(w), high)
          for d, w, high in ((42.5, 3.4, -mm(1.3)), (34.4, 4.6, PROUD), (26.0, 4.6, PROUD), (17.4, 4.6, PROUD),
                             (8.6, 4.6, PROUD))],
    bars=[ak.Bar(mm(l), mm(6.0), mm(52.5), mm(3.4), PROUD) for l in (233.5, 243.5)],
    plate=(mm(10.0), PROUD), spine=(mm(4.0), mm(1.2)))
MAGAZINE = ak.Magazine(ak762._calibre(length=LENGTH, step=math.radians(4.2)), LONG)

LEAN = math.radians(20.0)
RADIUS, THICK = 67.0, 62.0
CENTRE = Vector((0.0, -mm(53.6), -mm(67.6)))
AHEAD = Vector((0.0, -math.cos(LEAN), math.sin(LEAN)))
DOWN = Vector((0.0, -math.sin(LEAN), -math.cos(LEAN)))
SIDE = Vector((1.0, 0.0, 0.0))
SEGS = 44
# from the rear face forward: (along the drum's axis, radius) in mm
SHELL = [(4.0, 14.0), (4.0, 40.0), (2.2, 43.0), (0.0, 45.0), (0.0, 60.5), (1.2, 63.4), (3.6, 65.0), (10.0, 65.0),
         (12.0, 67.0), (18.0, 67.0), (20.0, 64.4), (25.0, 64.4), (27.0, 67.0), (33.0, 67.0), (35.0, 64.4), (40.0, 64.4),
         (42.0, 67.0), (49.5, 67.0), (51.0, 65.6), (52.4, 65.6), (53.4, 68.4), (58.4, 68.4), (60.4, 66.6), (61.4, 63.0),
         (61.4, 47.0), (59.6, 44.6), (59.6, 14.0)]


def _face(across, down, ahead):
    """A point on the drum: mm across to the gun's left, down its face, and ahead of its rear."""
    return CENTRE + SIDE * mm(across) + DOWN * mm(down) + AHEAD * mm(ahead - THICK / 2)


def _plate(bm, outline, back, front, edge):
    """A flat piece on the drum's front, from (across, down) points going round it."""
    middle = (sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline))

    def ring(ahead, inset):
        out = []
        for a, d in outline:
            v = Vector((a - middle[0], d - middle[1]))
            v *= 1 - inset / v.length
            out.append(_face(middle[0] + v.x, middle[1] + v.y, ahead))
        return out
    mesh.loft(bm, [ring(back, 0.0), ring(front - edge, 0.0), ring(front, edge)])


def _bar(across, down, half, reach, round_r=None, segs=4):
    r = half if round_r is None else round_r
    out = []
    for ca, cd, a0 in ((half - r, reach - r, 0), (r - half, reach - r, 90), (r - half, r - reach, 180),
                       (half - r, r - reach, 270)):
        for k in range(segs + 1):
            a = math.radians(a0 + 90 * k / segs)
            p = (across + ca + r * math.cos(a), down + cd + r * math.sin(a))
            if not out or math.dist(p, out[-1]) > 0.05:
                out.append(p)
    return out if math.dist(out[0], out[-1]) > 0.05 else out[:-1]


class Drum(ak.Magazine):
    """The box magazine's top end on a drum that leans forward."""

    def _floor(self, bm):
        base = CENTRE - AHEAD * mm(THICK / 2)
        mesh.lathe(bm, [(mm(t), mm(r)) for t, r in SHELL], base, AHEAD, SEGS)
        self._shoulder(bm)
        # the plate the winding key folds into, the key and its ribbed grip
        _plate(bm, _bar(0.0, 2.0, 11.0, 34.0), 58.0, 63.4, 0.8)
        _plate(bm, _bar(0.0, 9.0, 6.4, 24.0), 60.2, 66.4, 0.7)
        for k in range(4):
            _plate(bm, _bar(0.0, 14.0 + 4.4 * k, 5.2, 1.5, 0.7, 1), 65.0, 68.4, 0.5)
        mesh.lathe(bm, [(0, mm(5.0)), (mm(5.8), mm(5.0)), (mm(6.6), mm(4.0))], _face(0.0, -8.6, 62.0), AHEAD, 14)
        # the cover's hinge on one side and its latch on the other
        mesh.cylinder(bm, _face(68.4, -9.0, 53.0), _face(68.4, 9.0, 53.0), mm(3.0), 10)
        _side_block(bm, -1, 9.0, 44.0, 62.6)

    def _shoulder(self, bm):
        """The sloping neck between the box magazine's end and the drum."""
        rings = []
        for z, half, y0, y1 in ((mm(3.4), 14.0, -58.6, 0.6), (mm(2.0), 15.6, -60.4, 1.8), (-mm(4.0), 18.5, -60.6, 1.8),
                                (-mm(13.0), 25.0, -60.2, 0.2), (-mm(26.0), 34.0, -60.0, -9.0),
                                (-mm(40.0), 38.0, -58.0, -14.0)):
            r = 3.0
            ring = []
            for cx, cy, a0 in ((half - r, y1 - r, 0), (r - half, y1 - r, 90), (r - half, y0 + r, 180),
                               (half - r, y0 + r, 270)):
                for k in range(3):
                    a = math.radians(a0 + 45 * k)
                    ring.append((mm(cx + r * math.cos(a)), mm(cy + r * math.sin(a)), z))
            rings.append(ring)
        mesh.loft(bm, rings)


def _side_block(bm, side, half, back, front):
    rings = []
    for out, e in ((64.0, 0.0), (70.2, 0.0), (71.0, 0.8)):
        rings.append([_face(side * out, d, a) for d, a in ((-half + e, back + e), (half - e, back + e),
                                                            (half - e, front - e), (-half + e, front - e))])
    mesh.loft(bm, rings)


NECK = ak.Variant("rpk75", plate=(mm(10.0), PROUD), spine=(mm(4.0), mm(1.2)))
DRUM_MAGAZINE = Drum(ak762._calibre(length=mm(14.0)), NECK)


def _placed(magazine, suffix, matrix, body_mat, case_mat, bullet_mat, collection, prefix):
    body = magazine.place(matrix, body_mat, case_mat, bullet_mat, collection, prefix)
    body.name = body.data.name = prefix + suffix
    return body


def place(matrix, body_mat, case_mat, bullet_mat, collection=BOX, prefix="AK762RPK"):
    return _placed(MAGAZINE, "_Mag40", matrix, body_mat, case_mat, bullet_mat, collection, prefix)


def place_drum(matrix, body_mat, case_mat, bullet_mat, collection=DRUM, prefix="AK762DRUM"):
    return _placed(DRUM_MAGAZINE, "_Mag75", matrix, body_mat, case_mat, bullet_mat, collection, prefix)
