"""The lower receiver: a folded trough with the magazine's housing, the trigger's housing and the
sheet-metal butt fixed to it."""
from weapon_kit import mesh

from . import frame, receiver, shading, sheet
from .frame import BORE_Z, P, Y, Z, made, mm, pts

FRONT_COL, REAR_COL = 1329.5, 52.5
WELL = [(575, 187, 1.5), (581.5, 177.6, 1.5), (848, 177.6, 1.5), (852.5, 182.5, 1.0), (840, 204, 6), (829, 221.5, 3), (822, 229.6, 1.5), (598, 274, 3), (590, 276.6, 1.5),
        (576.5, 276.6, 2)]
SKIRT = ((597.0, 274.6), (823.0, 229.8))  # along the housing's foot, where its sides flare out
POCKET = [(589.6, 150), (799.4, 150), (802.0, 300), (593.0, 300)]
POCKET_HALF = 21.6
GROUP = [(411, 190.0, 0), (577, 190.0, 0), (577, 235.4, 0), (453.5, 235.4, 2.5)]
GROUP_HALF = 16.4
BUTT = [(49.5, 188, 0), (57.4, 299.5, 1.5), (69, 298.2, 1.5), (214, 279.2, 1.5), (254.5, 188, 0)]
BUTT_HOLE = [(68.6, 192.6, 0.8), (69.2, 257.4, 0.8), (208, 238.8, 9), (221.5, 230, 6), (238, 192.6, 0.8)]
BUTT_HALF = 13.0
FLANGE = [(251.4, 190), (212.6, 279.6)]
PLATE = [(39.5, 121.5, 0.6), (50, 121.5, 0.6), (50.0, 168, 20), (57.2, 298.2, 0.8), (46.5, 296.4, 0.8), (39.5, 160, 30)]
LUG = [(901, 190, 0), (901, 210.4, 0.8), (930, 210.4, 1.5), (938, 190, 0)]


def _lower(bm):
    y0, y1 = Y(FRONT_COL), Y(REAR_COL)
    sheet.folded(bm, frame.LOWER, 4.5, mm(frame.SHEET), y0, y1)
    sheet.plug(bm, frame.LOWER, 4.5, mm(1.2), y0 + mm(5.6), y0 + mm(9.6))
    mesh.slab(bm, pts(WELL), -mm(frame.WELL_HALF), mm(frame.WELL_HALF), mm(1.2), steps=2)
    for side in (1, -1):
        _skirt(bm, side)
    mesh.slab(bm, pts(GROUP), -mm(GROUP_HALF), mm(GROUP_HALF), mm(2.0), steps=2)
    mesh.slab(bm, pts(BUTT), -mm(BUTT_HALF), mm(BUTT_HALF), mm(2.4), steps=2)
    mesh.prism(bm, mesh.strip([P(*p) for p in FLANGE], mm(2.4)), -mm(16.0), mm(16.0))
    mesh.slab(bm, pts(PLATE), -mm(19.0), mm(19.0), mm(2.0), steps=2)
    mesh.slab(bm, pts(LUG), -mm(6.0), mm(6.0), mm(1.2), steps=1)


def _skirt(bm, side):
    """The foot of the housing's side turns out, to guide the magazine in."""
    x = frame.WELL_HALF
    rings = []
    for t, out in ((0.0, 0.15), (0.035, 1.0), (0.985, 1.0), (1.0, 0.7)):
        col, row = (a + (b - a) * t for a, b in zip(*SKIRT))
        rings.append([(side * mm(u), *P(col, row - v)) for u, v in
                      ((x - 3.0, 12.0), (x + 0.1, 11.0), (x + 4.2 * out, 2.6), (x + 4.4 * out, 1.0), (x + 3.6 * out, 0.0), (x - 3.0, 0.0))])
    mesh.loft(bm, rings)


def _lower_cuts(bm):
    mesh.cylinder(bm, (0, Y(1340), BORE_Z), (0, Y(1300), BORE_Z), mm(16.3), 40)
    mesh.prism(bm, [P(*p) for p in POCKET], -mm(POCKET_HALF), mm(POCKET_HALF))
    for c in receiver.SLOTS:
        slot = [(c - 14.4, 176.4, 4.0), (c + 14.4, 176.4, 4.0), (c + 14.4, 187.6, 4.0), (c - 14.4, 187.6, 4.0)]
        mesh.prism(bm, mesh.fillet(pts(slot), 0.0, segs=4), -mm(40), mm(40))
    mesh.prism(bm, mesh.fillet(pts(BUTT_HOLE), 0.0, segs=4), -mm(30), mm(30))
    # the trough's front corner is cut away
    mesh.prism(bm, [P(1335, 181), P(1335, 200), P(1319, 200), P(1326.5, 190)], -mm(40), mm(40))
    mesh.box(bm, (-mm(4.2), Y(551), Z(240)), (mm(4.2), Y(520), Z(200)))
    mesh.box(bm, (-mm(3.6), Y(593.8), Z(285)), (mm(3.6), Y(579.0), Z(262)))
    receiver.hole(bm, P(918, 203), mm(2.6), mm(20))


def build():
    made("Lower", _lower, shading.RECEIVER, 0.45, segments=1, cut=_lower_cuts)
