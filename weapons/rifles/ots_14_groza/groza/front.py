"""The gas tube and barrel, and what goes on the muzzle: the sleeve with its upright foregrip, or the suppressor."""
import math

from weapon_kit import mesh
from weapon_kit.ak import barrel as ak
from weapon_kit.maker import TURNED
from weapon_kit.shapes import crease, turned

from . import frame, shading
from .frame import BORE_Z, MUZZLE, POST_COL, P, Q, Y, Z, made, mm

BORE = mm(4.65)
GAS_Z = P(1440, 331)[1]
# column, radius: the bare muzzle is the short version's, with the thread the suppressor screws onto
LINE = [(MUZZLE, 6.4), (MUZZLE - 5, 8.0), (MUZZLE - 30, 8.0), (MUZZLE - 33, 7.2), (MUZZLE - 47, 7.2), (MUZZLE - 50, 8.0), (1520, 8.0), (1516, 8.8)]
TUBE = [(1462, 7.8), (1434, 7.8), (1432, 9.4), (1414, 9.4)]

# the sleeve, in the sister picture's columns: a tube, and a shell under it that ends in a lip for the hand
COLLAR = [(787.6, 13.4), (788.6, 14.4), (807, 14.4), (808.4, 13.8)]
SLEEVE = [(807, 13.8), (969, 13.8), (973.6, 12.9), (977, 11.6)]
THROAT = [(1000, 10.6), (800, 10.6), (797, 9.6), (780, 9.6)]
# column, foot row, half width
SHELL = [(822.4, 199.6, 14.2), (824, 202.4, 15.2), (828, 203.2, 15.4), (870, 203.2, 15.4), (912, 203.0, 15.4), (944, 202.4, 15.4), (954, 203.6, 15.3), (959, 208.4, 15.0),
         (962.4, 213.4, 14.6), (966, 215.8, 14.0), (971, 215.8, 13.6), (974.6, 213.4, 13.2), (976.8, 207.0, 12.8)]
SHELL_TOP = 174.6
AXIS = 890.5  # the foregrip's
# row, radius in the sister picture's pixels
GRIP = [(196, 15.0), (203, 19.4), (206.4, 17.2), (212, 16.4), (222, 17.2), (235, 19.4), (250, 21.2), (264, 21.9), (274.6, 21.8), (276.4, 20.8), (277.6, 18.6), (280.6, 18.6),
        (282, 21.2), (283.2, 21.9), (285.6, 21.9), (287, 21.0), (288.4, 18.2), (291.6, 18.2), (293, 20.6), (294.2, 21.2), (296.6, 21.2), (298, 20.4), (299.4, 17.4),
        (302.4, 17.4), (303.8, 19.2), (305, 19.8), (307, 19.8), (308.4, 19.0), (309.8, 16.0), (312.4, 16.0), (314, 18.4), (318, 18.2), (328, 15.8), (331, 14.0)]

# the suppressor: distance ahead of the handle's front face, radius. The published 720 mm sets its length
CAN_FRONT = mm(720) - (Y(frame.BUTT_COL) - Y(POST_COL))
CAN = [(6.4, 15.4), (6.4, 22.0), (8.4, 24.3), (27.6, 24.3), (28.0, 24.7), (28.6, 25.1), (48.4, 25.1), (49.0, 24.7), (49.6, 24.3), (59.0, 24.3), (60.2, 23.4), (61.0, 21.8),
       (66.0, 21.8), (69.0, 19.4), (106.0, 19.4), (106.6, 20.2)]
CAN_END = [(24.4, 20.2), (23.6, 19.3), (4.6, 19.3), (1.6, 18.2), (0.0, 15.6), (0.0, 8.6), (2.2, 7.0), (2.2, 5.8)]  # from its front end
CAN_BORE, CAN_NECK, CAN_THROAT = mm(5.8), mm(8.4), mm(12.4)
KNURL = (CAN_FRONT - mm(24.4), mm(106.6))  # the rough part of the tube


def _barrel(bm):
    back = Y(MUZZLE) + frame.BARREL
    ak.barrel(bm, BORE_Z, [(Y(c), mm(r)) for c, r in LINE] + [(back, mm(8.8))], bore=BORE, segs=26)


def _gas_tube(bm):
    turned(bm, [(Y(c), mm(r)) for c, r in TUBE], GAS_Z, 22)
    # the dark tray between the handguard and the body
    y0, y1 = Y(1412), Y(1062)
    mesh.loft(bm, [mesh.rounded_rect(y, mm(11.5), Z(376), Z(338), mm(1), mm(3)) for y in (y0, y1)])


def _sleeve(bm):
    for line in (COLLAR, SLEEVE):
        turned(bm, [(Q(c, 0)[0], mm(r)) for c, r in reversed(line)], BORE_Z, 36)
    top = Q(0, SHELL_TOP)[1]
    rings = []
    for col, foot, half in SHELL:
        y, z = Q(col, foot)
        rings.append(mesh.rounded_rect(y, mm(half), z, top, mm(12.4), mm(1.0), corner=8))
    mesh.loft(bm, rings)


def _sleeve_cuts(bm):
    turned(bm, [(Q(c, 0)[0], mm(r)) for c, r in THROAT], BORE_Z, 28)


def _foregrip(bm):
    y, z = Q(AXIS, GRIP[0][0])
    mesh.lathe(bm, [(z - Q(AXIS, row)[1], frame.FRAME.px(r * frame.K)) for row, r in GRIP], (0, y, z), (0, 0, -1), 26)


def _can(bm):
    post = Y(POST_COL)
    line = [(post - mm(d), mm(r)) for d, r in CAN] + [(post - CAN_FRONT + mm(d), mm(r)) for d, r in CAN_END]
    line += [(post - mm(62), CAN_BORE), (post - mm(58), CAN_NECK), (post - mm(13), CAN_NECK), (post - mm(12), CAN_THROAT), (post - mm(6.4), CAN_THROAT)]
    turned(bm, line[::-1], BORE_Z, 40, closed=True)


def _can_cuts(bm):
    """The claws of the locking ring at the rear, and the flats round the collar."""
    y = Y(POST_COL)
    for k in range(12):
        a = math.tau * (k + 0.5) / 12
        x, z = math.sin(a), math.cos(a)
        mesh.cylinder(bm, (x * mm(14), y - mm(6.2), BORE_Z + z * mm(14)), (x * mm(30), y - mm(6.2), BORE_Z + z * mm(30)), mm(2.6), 8)
        for d0, d1 in ((11.0, 25.6), (51.6, 57.4)):
            mesh.cylinder(bm, (x * mm(26.4), y - mm(d1), BORE_Z + z * mm(26.4)), (x * mm(26.4), y - mm(d0), BORE_Z + z * mm(26.4)), mm(3.4), 8)


def build():
    dark = shading.BARREL
    crease(made("Barrel", _barrel, dark, 0.2, angle=TURNED, segments=1))
    crease(made("GasTube", _gas_tube, dark, 0.2, angle=TURNED, segments=1))
    front = made.into(frame.FOREGRIP)
    sleeve = front("Sleeve", _sleeve, shading.SLEEVE, 0.25, angle=TURNED, sharp=36, segments=1, cut=_sleeve_cuts)
    crease(front("Foregrip", _foregrip, shading.SLEEVE, 0.2, angle=TURNED, segments=1, parent=sleeve), 36)
    made.into(frame.SUPPRESSOR)("Suppressor", _can, shading.CAN, 0.2, (0.0, Y(POST_COL) - mm(6.4), BORE_Z), TURNED, sharp=34, segments=1, cut=_can_cuts)
