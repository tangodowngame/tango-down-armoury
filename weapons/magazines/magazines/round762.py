from weapon_kit import mesh

from . import round556

mm = mesh.mm_

CASE = ((0.0, 5.97), (1.0, 5.97), (1.4, 5.15), (2.4, 5.15), (3.2, 5.98), (39.6, 5.77),
        (43.6, 4.39), (51.18, 4.39))
BULLET = ((51.1, 3.91), (57.0, 3.40), (65.0, 1.60), (71.1, 0.0))
LENGTH = mm(71.1)
DIAMETER = mm(11.94)


def build(bm, base, forward, up, brass, copper, sides=6, arc=None, start=0.0, end=None):
    round556.build(bm, base, forward, up, brass, copper, sides=sides, arc=arc, start=start,
                   end=end, case=CASE, bullet=BULLET)
