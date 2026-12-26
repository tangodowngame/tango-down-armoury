"""The 9x39 round: a 7.62x39 case opened out for a long, heavy bullet."""
from weapon_kit import mesh

from . import round556

mm = mesh.mm_

CASE = ((0.0, 5.35), (0.4, 5.67), (1.5, 5.67), (1.9, 4.85), (2.7, 4.85), (3.4, 5.62), (31.0, 5.30), (33.6, 5.08),
        (38.76, 5.06))
BULLET = ((38.6, 4.63), (43.0, 4.60), (49.0, 3.55), (53.5, 1.85), (55.6, 0.60), (56.0, 0.0))
LENGTH = mm(56.0)
RIM = mm(11.34)


def build(bm, base, forward, up, case, bullet, sides=12, arc=None, start=0.0, end=None):
    round556.build(bm, base, forward, up, case, bullet, sides=sides, arc=arc, start=start, end=end, case=CASE,
                   bullet=BULLET)
