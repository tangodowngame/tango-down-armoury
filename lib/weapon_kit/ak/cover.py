"""The pressed top cover, whose rear end slopes down to the catch."""
from .. import mesh
from ..mesh import mm_ as mm

# half the section, crown to foot: (depth, half width) in mm. A narrow round back stands on a
# wider skirt, and the foot turns in a little.
SMOOTH = ((0.0, 2.2), (0.5, 5.0), (1.6, 7.6), (3.4, 9.6), (6.0, 10.9), (9.5, 11.4), (12.4, 11.8),
          (14.4, 13.0), (16.0, 15.2), (17.2, 16.8), (18.6, 17.4), (27.4, 17.4), (28.2, 16.0), (32.6, 16.0))
# the hundred series' cover: a narrow round back on a skirt, which pressed panels widen
HUNDRED = ((0.0, 2.2), (0.5, 5.0), (1.6, 7.6), (3.4, 9.6), (6.0, 10.9), (9.5, 11.4), (12.4, 11.8), (14.4, 13.0),
           (16.0, 15.0), (17.2, 16.0), (18.6, 16.4), (30.8, 16.4), (35.0, 16.1))
WALL = mm(0.7)


def _ring(section, crown, inset=0.0, foot=0.0):
    side = [(mm(h), crown - mm(d)) for d, h in section]
    loop = side + [(-x, z) for x, z in reversed(side)]
    if inset:
        loop = mesh.offset(loop, inset)
    n = len(side)
    return [(x, z - foot if i in (n - 1, n) else z) for i, (x, z) in enumerate(loop)]


class Cover:
    """`crown` is the height of its back, `slope` a (y, z) point the 45 degree rear end passes
    through, `rear` the y its lower end stops at."""

    def __init__(self, crown, y_front, slope, rear, section=SMOOTH, lean=1.0):
        self.crown, self.front, self.slope, self.rear = crown, y_front, slope, rear
        self.section, self.lean = section, lean

    def _end(self, loop, ahead):
        y, z0 = self.slope
        return [(x, min(self.rear, y + (z0 - z) * self.lean) - ahead, z) for x, z in loop]

    def build(self, bm):
        rings = [self._end(_ring(self.section, self.crown, i), a)
                 for i, a in ((mm(2.6), 0.0), (mm(1.2), mm(0.5)), (mm(0.4), mm(1.5)), (0.0, mm(3.2)))]
        mesh.loft(bm, rings + [[(x, self.front, z) for x, z in _ring(self.section, self.crown)]])

    def hollow(self, bm):
        """Cutter for the inside, open below and at the front."""
        loop = _ring(self.section, self.crown, WALL, mm(6))
        mesh.loft(bm, [self._end(loop, mm(4.0)), [(x, self.front - mm(8), z) for x, z in loop]])


def catch(bm, at, half=mm(5.2)):
    """The recoil spring's button in the cover's rear end; `at` is its rear face's middle."""
    y, z = at
    mesh.slab(bm, [(y, z - mm(3.8), mm(0.6)), (y, z - mm(0.2), mm(1)), (y - mm(3.5), z + mm(4), mm(1)),
                   (y - mm(12), z + mm(4), 0.0), (y - mm(12), z - mm(3.8), 0.0)], -half, half, mm(0.6), steps=1)
