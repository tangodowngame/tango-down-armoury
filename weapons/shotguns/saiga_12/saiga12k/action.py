"""The long top cover with its port, the bolt carrier, and the flap on the carrier that shuts the port behind
the handle."""
from weapon_kit import mesh
from weapon_kit.ak import cover as ak_cover
from weapon_kit.shapes import crease, lerp_line, oval, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, P, Y, Z, curve, made, mm, pts

CROWN_ROW = 25.6
COVER = ak_cover.Cover(Z(CROWN_ROW), Y(903.0), P(514.6, 25.6), Y(461.0), ak_cover.HUNDRED, 0.96)
HOLLOW = ak_cover.Cover(Z(CROWN_ROW), Y(903.0), P(523.6, 25.6), Y(440.0), ak_cover.HUNDRED, 0.96)
PANEL_RIGHT = [(486, 61.4, 1.4), (582, 61.4, 1.0), (567, 76, 3), (566, 92.4, 0.8), (459, 92.4, 1.4)]
PANEL_LEFT = [(486, 61.4, 1.4), (900, 61.4, 0.8), (900, 92.4, 0.8), (459, 92.4, 1.4)]
PANEL_X = (mm(16.0), mm(17.6))
# the slot over the selector's plate and the port, and the left side's step over the receiver's taller front
PORT = [(600, 114, 0), (607, 91.4, 3), (631, 73.0, 7), (690.4, 71.4, 0), (690.4, 28.2, 5.4), (862, 28.2, 7), (892, 46.4, 5), (914, 48.0, 0), (914, 114, 0)]
LEFT_STEP = [(814, 114, 0), (816.4, 88.8, 1), (830.4, 69.2, 1), (914, 69.2, 0), (914, 114, 0)]

CARRIER = (900.0, 690.0)
FLANK = [(744, 88.2, 0.6), (744, 71.0, 0.6), (798, 71.0, 1), (803, 66.2, 1), (904.6, 66.2, 0.8), (904.6, 82.4, 0.8), (803, 82.4, 1.6), (796, 88.2, 1.6)]
FLANK_X = mm(15.0)
FLANK_POCKET = [(824, 68.6, 0.6), (886, 68.6, 0.6), (886, 80.4, 0.6), (834, 80.4, 0.6)]
HANDLE = (898.6, 73.6)
# x, half length, half height, how far back
STEM = ((-10.0, 3.6, 4.0, 0.8), (-17.0, 3.8, 4.2, 0.8), (-20.0, 3.9, 4.5, 0.8), (-25.0, 3.7, 4.7, 0.5), (-31.0, 3.5, 4.7, 0.0), (-36.0, 3.3, 4.5, -0.4),
        (-39.0, 2.8, 4.0, -0.6), (-40.8, 1.9, 2.8, -0.7), (-41.4, 0.9, 1.3, -0.7))

FLAP_REAR, FLAP_FOOT = 688.6, 69.0
FLAP_FRONT = curve([(26, 778), (44, 778), (50, 777.2), (54, 773.6), (58, 767.0), (62, 760.4), (66, 754.6), (70, 749.4)])
FLAP_IN, FLAP_THICK = mm(1.8), mm(0.9)


def _cover(bm):
    COVER.build(bm)
    side_slab(bm, -1, pts(PANEL_RIGHT), *PANEL_X, mm(0.5), segs=2)
    side_slab(bm, 1, pts(PANEL_LEFT), *PANEL_X, mm(0.5), segs=2)


def _cover_cuts(bm):
    HOLLOW.hollow(bm)
    side_slab(bm, -1, pts(PORT), mm(3), mm(30), segs=6)
    side_slab(bm, 1, pts(LEFT_STEP), mm(3), mm(30), segs=2)


def _carrier(bm):
    y0, y1, e = Y(CARRIER[0]), Y(CARRIER[1]), mm(1.0)
    ends = ((y0, e), (y0 + e, 0.0), (y1 - e, 0.0), (y1, e))
    mesh.loft(bm, [mesh.rounded_rect(y, mm(13.4) - d, BORE_Z + mm(0.8) + d, BORE_Z + mm(17.6) - d, mm(1), mm(1.6)) for y, d in ends])
    mesh.loft(bm, [mesh.rounded_rect(y, mm(8.8) - d, BORE_Z + mm(4), BORE_Z + mm(32.6) - d, mm(1), mm(8.4), corner=7) for y, d in ends])
    side_slab(bm, -1, pts(FLANK), mm(10), FLANK_X, mm(1.1), steps=2)
    y, z = P(*HANDLE)
    mesh.loft(bm, [[(mm(x), y + mm(ry * u + back), z + mm(rz * v)) for u, _, v in oval(0, 1.0, -1.0, 1.0, 2.3, 20)] for x, ry, rz, back in STEM])


def _carrier_cuts(bm):
    # the breech stands in its front end
    turned(bm, [(Y(CARRIER[0] + 4), mm(11.4)), (Y(CARRIER[0] - 16), mm(11.4))], BORE_Z, 20)
    side_slab(bm, -1, pts(FLANK_POCKET), FLANK_X - mm(1.4), FLANK_X + mm(5))


def _flap(bm):
    """A bent sheet under the cover, from just over its top down the right side."""
    crown, foot = Z(CROWN_ROW), Z(FLAP_FOOT)
    extra = (4.6, 7.6, 11.0, 13.4, 20.4, 22.6, 24.6)
    section = sorted([*ak_cover.HUNDRED, *((d, lerp_line(ak_cover.HUNDRED, d)) for d in extra)])
    loop = [(mm(h), crown - mm(d)) for d, h in section]
    loop += [(-x, z) for x, z in reversed(loop)]
    n = len(section)
    sheet = []
    for inset in (FLAP_IN, FLAP_IN + FLAP_THICK):
        line = mesh.offset(loop, inset)[n:] + mesh.offset(loop, inset)[:4]
        kept = [p for p in line if p[1] > foot + mm(0.3)]
        below = line[len(line) - len(kept) - 1]
        t = (foot - below[1]) / (kept[0][1] - below[1])
        sheet.append([(below[0] + (kept[0][0] - below[0]) * t, foot), *kept])
    row = frame.FRAME.grip_row

    def front(z):
        return Y(lerp_line(FLAP_FRONT, row - z / frame.px(1)))
    lines = [[bm.verts.new((x, y if y is not None else front(z), z)) for x, z in side] for side in sheet for y in (Y(FLAP_REAR), None)]
    a0, a1, b0, b1 = lines
    for i in range(len(a0) - 1):
        for p, q in ((a0, a1), (b1, b0), (a1, b1), (b0, a0)):
            mesh._face(bm, (p[i], p[i + 1], q[i + 1], q[i]))
    for i in (0, -1):
        mesh._face(bm, (a0[i], a1[i], b1[i], b0[i]))


def build():
    made("TopCover", _cover, shading.COVER, 0.25, angle=60, segments=1, cut=_cover_cuts, merge=mm(0.12))
    at = (0.0, Y(CARRIER[0]), BORE_Z)
    carrier = crease(made("BoltCarrier", _carrier, shading.BLUED, 0.3, at, segments=1, cut=_carrier_cuts), 45)
    crease(made("PortFlap", _flap, shading.COVER, 0.2, at, 179, segments=1, parent=carrier), 45)
