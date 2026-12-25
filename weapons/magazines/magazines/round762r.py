"""The rimmed 7.62x54R, for the SVD's magazine and the PKM's belt."""
from weapon_kit import mesh

from . import round556

mm = mesh.mm_

CASE = ((0.0, 6.9), (0.3, 7.24), (1.35, 7.24), (1.65, 6.9), (1.7, 6.2), (39.2, 5.80), (44.5, 4.27),
        (53.72, 4.27))
BULLET = ((53.6, 3.96), (62.0, 3.50), (70.0, 1.90), (76.4, 0.55), (77.16, 0.0))
LENGTH = mm(77.16)
RIM = mm(14.48)


def build(bm, base, forward, up, brass, copper, sides=6, arc=None, start=0.0, end=None):
    round556.build(bm, base, forward, up, brass, copper, sides=sides, arc=arc, start=start,
                   end=end, case=CASE, bullet=BULLET)
