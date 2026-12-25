"""The fixed plastic stock of the improvement programme, with its steel butt plate."""
from weapon_kit import grip, mesh

from . import shading
from .frame import K, S, made, mm, pts

# down the stock from the receiver: comb point, belly point (S), half width in mm, squareness and how
# much narrower the comb is than the belly. Behind the grip the sections fan round the front of the toe.
STATIONS = [((322, 202), (350, 288.5), 18.6, 2.7, 0.06), ((317, 205), (341.5, 288.5), 18.5, 2.7, 0.06), ((307, 211), (330, 288.5), 18.2, 2.6, 0.06),
            ((284, 226.5), (300, 288), 17.0, 2.5, 0.07), ((262, 234), (270, 288.5), 16.5, 2.45, 0.08),
            ((233, 240), (240, 294), 16.3, 2.4, 0.08), ((206, 245), (218, 299.5), 16.4, 2.4, 0.09),
            ((191, 246.5), (203, 303.5), 16.9, 2.5, 0.10), ((181, 244), (195.5, 312), 17.5, 2.6, 0.13),
            ((173, 238.5), (193.5, 321), 18.0, 2.8, 0.16), ((166, 232), (197, 332), 18.6, 3.0, 0.19),
            ((158.5, 224.5), (201.5, 340), 19.2, 3.1, 0.20), ((150, 218.8), (197, 347), 19.6, 3.2, 0.20),
            ((138, 215), (182, 349.8), 20.0, 3.3, 0.18), ((116, 212.4), (145, 351.4), 20.4, 3.4, 0.15),
            ((62.5, 207.5), (62.5, 355.5), 19.9, 3.5, 0.12),
            ((54, 209), (54, 353), 19.3, 3.5, 0.12)]
PLATE = [(47, 212, 4.2), (50, 205, 4.2), (60.5, 205.5, 4.2), (60.5, 357.5, 3), (51, 357.5, 5), (47, 341, 12)]


def _stock(bm):
    mesh.loft(bm, [grip.ring(S.P(*top), S.P(*foot), mm(half), square, egg, 26)
                   for top, foot, half, square, egg in STATIONS])
    # the steel end cap that hooks on to the receiver
    cap = pts([(320, 201, 2.2), (326, 194, 2.2), (333, 194, 2.2), (357, 290, 2.2), (344, 290, 2.2)], S)
    mesh.slab(bm, cap, -mm(22.2), mm(22.2), mm(2.0), steps=2)


def _plate(bm):
    mesh.slab(bm, pts(PLATE, S), -mm(20.6), mm(20.6), mm(4.0), steps=2)
    # the folded shoulder rest along the top edge, and the sling loop
    mesh.slab(bm, pts([(49, 206, 0), (49, 200.5, 1), (63, 201.5, 1), (63, 207.5, 0)], S), -mm(9), mm(9), mm(1.0),
              steps=1)
    y, z = S.P(57, 194)
    mesh.lathe(bm, [(-mm(1.8), mm(3.4)), (-mm(1.8), mm(6.4)), (mm(1.8), mm(6.4)), (mm(1.8), mm(3.4))],
               (0, y, z), (1, 0, 0), 18, closed=True)


def build():
    stock = made("Stock", _stock, shading.POLYMER, 0.35, (0.0, *K.P(833, 777)), angle=179.0)
    made("ButtPlate", _plate, shading.STEEL, 0.3, (0.0, *S.P(50, 280)), angle=179.0, parent=stock)
