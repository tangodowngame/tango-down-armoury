"""The .50 BMG round (12.7x99 mm), from its published chamber drawing's nominal sizes."""
from weapon_kit import mesh

from . import round556

mm = mesh.mm_

CASE = ((0.0, 9.9), (0.4, 10.2), (1.9, 10.2), (2.4, 8.7), (4.3, 8.7), (5.6, 10.15), (76.4, 9.1), (82.4, 7.12), (99.3, 7.12))
BULLET = ((99.1, 6.49), (104.0, 6.40), (112.0, 5.70), (121.0, 4.35), (130.0, 2.45), (136.5, 0.90), (138.4, 0.0))
LENGTH = mm(138.4)
DIAMETER = mm(20.4)


def build(bm, base, forward, up, brass, copper, sides=12, arc=None, start=0.0, end=None):
    round556.build(bm, base, forward, up, brass, copper, sides=sides, arc=arc, start=start, end=end, case=CASE, bullet=BULLET)
