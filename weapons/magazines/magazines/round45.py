"""The .45 ACP round."""
from weapon_kit import mesh

from . import round556

mm = mesh.mm_

CASE = ((0.0, 6.05), (1.1, 6.05), (1.5, 5.1), (2.2, 5.1), (3.0, 6.05), (22.8, 5.95))
BULLET = ((22.7, 5.72), (26.0, 5.45), (29.0, 4.3), (31.2, 2.5), (32.4, 0.0))
LENGTH = mm(32.4)
DIAMETER = mm(12.1)


def build(bm, base, forward, up, brass, copper, **kw):
    round556.build(bm, base, forward, up, brass, copper, case=CASE, bullet=BULLET, **kw)
