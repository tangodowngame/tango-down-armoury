"""The barrel with its flash hider and the ribbed handle it is changed by. It comes out forwards by
FORWARD, turns out to the right by SWING degrees about its bearing ring, then draws back."""
import math

from weapon_kit import mesh
from weapon_kit.hk_rifle import TURNED
from weapon_kit.shapes import crease, oval, turned

from . import frame, shading
from .frame import BORE_Z, F, K, made, mm

Y, Z = K.Y, K.Z
R = mm(10.25)
HIDER = mm(51.0)
BORE_R, HIDER_BORE = mm(3.9), mm(6.4)
FORWARD, SWING = mm(50), 8.0
PAD = (1508.0, 1676.0)


def _barrel(bm):
    y0 = frame.BARREL_FRONT
    end = frame.BREECH_Y - y0
    at = lambda col: Y(col) - y0
    mesh.lathe(bm, [(mm(60), 0), (mm(60), BORE_R), (mm(1.0), BORE_R), (0, BORE_R + mm(0.8)), (0, mm(7.0)),
                    (mm(26), mm(7.0)), (mm(26), mm(8.4)), (frame.MUZZLE_Y + HIDER + mm(1.2) - y0, mm(8.4)),
                    (frame.MUZZLE_Y + HIDER + mm(1.2) - y0, R),
                    (at(1478), R), (at(1482), mm(11.6)), (at(1712), mm(11.6)), (at(1716), mm(10.6)), (end - mm(2), mm(10.6)),
                    (end, mm(9.6)), (end, mm(6.4)), (end - mm(10), 0)], (0, y0, BORE_Z), (0, 1, 0), 24)


def _hider(bm):
    line = [(0, 7.2), (0.7, 8.8), (2.2, 9.8), (4.6, 10.4), (32.6, 10.4), (33.4, 9.9), (44.6, 9.9), (45.4, 10.3), (49.6, 10.3), (51.0, 9.4), (51.0, 6.6), (34.0, 6.6)]
    mesh.lathe(bm, [(mm(d), mm(r)) for d, r in line] + [(mm(34.0), HIDER_BORE), (0, HIDER_BORE)], (0, frame.MUZZLE_Y, BORE_Z), (0, 1, 0), 22, closed=True)


def _hider_cuts(bm):
    """Six long pointed slots, and a notch across the rim."""
    y0, y1, half = frame.MUZZLE_Y + mm(5.4), frame.MUZZLE_Y + mm(30.6), mm(2.5)
    slot = [(y0 + (y1 - y0) * (1 - math.cos(math.pi * k / 6)) / 2, s * half * math.sin(math.pi * k / 6) ** 0.8) for s, ks in ((-1, range(7)), (1, range(5, 0, -1))) for k in ks]
    for k in range(6):
        with mesh.transformed(bm, mesh.about((0, 0, BORE_Z), (0, 1, 0), 60.0 * k + 30.0)):
            mesh.prism(bm, [(y, BORE_Z + z) for y, z in slot], mm(4), mm(14))
    for s in (1, -1):
        mesh.prism(bm, [(frame.MUZZLE_Y - mm(2), BORE_Z - mm(2)), (frame.MUZZLE_Y + mm(2.8), BORE_Z - mm(2)), (frame.MUZZLE_Y + mm(2.8), BORE_Z + mm(2)),
                        (frame.MUZZLE_Y - mm(2), BORE_Z + mm(2))], *sorted((s * mm(5), s * mm(14))))


# the handle stands out to the right and down: its own axes are x along the arm, z across it
LEAN = mesh.about((0, 0, BORE_Z), (0, 1, 0), -19.0)


def _arm(bm):
    """The steel arm clamped round the barrel, and the catch under the handguard."""
    turned(bm, [(Y(1500), mm(11.0)), (Y(1500), mm(13.0)), (Y(1690), mm(13.0)), (Y(1690), mm(11.0))], BORE_Z, 24)
    with mesh.transformed(bm, LEAN):
        mesh.slab(bm, frame.pts([(1530, 376, 1), (1680, 376, 1), (1680, 422, 1), (1530, 422, 1)]), -mm(34), -mm(9), mm(1.4), steps=1)


def _pad(bm):
    """Moulded rubber with three grooves round it, and a crowned end."""
    y0, y1 = Y(PAD[0]), Y(PAD[1])
    mid, half = (y0 + y1) / 2, (y1 - y0) / 2
    line = [(30.0, 0.86)]
    for k in range(3):
        a = 32.6 + 5.6 * k
        line += [(a, 0.955), (a + 2.8, 0.97), (a + 3.2, 0.88), (a + 4.7, 0.88)]
    line += [(56.5, 1.0), (61.0, 0.985), (63.6, 0.90), (64.8, 0.74), (65.2, 0.45)]
    rings = []
    for x, k in line:
        # an oval laid across the arm: long along the gun
        ring = oval(0.0, half * k, -mm(18.5) * k, mm(18.5) * k, n=3.4, count=20)
        rings.append([(-mm(x), mid + u, BORE_Z + v) for u, _, v in ring])
    with mesh.transformed(bm, LEAN):
        mesh.loft(bm, rings)


def build():
    root = made("Barrel", _barrel, shading.BARREL, 0.3, (0.0, frame.RING_Y, BORE_Z), TURNED)
    crease(root, 35)
    made("FlashHider", _hider, shading.BARREL, 0.3, (0.0, frame.MUZZLE_Y, BORE_Z), TURNED, sharp=40, segments=1, cut=_hider_cuts,
         parent=root)
    made("BarrelArm", _arm, shading.BARREL, 0.3, segments=1, parent=root)
    crease(made("BarrelHandle", _pad, shading.RUBBER, 0.3, angle=TURNED, parent=root), 40)
