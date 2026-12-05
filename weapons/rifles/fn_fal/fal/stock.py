from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import Y, Z, mm

TOP = [(17, 147), (130, 147), (142, 156), (300, 155), (367, 150), (400, 145), (431, 138),
       (463, 129), (480, 121), (499, 110)]
BOTTOM = [(40, 362), (60, 362), (165, 314), (300, 266), (420, 228), (499, 206)]
REAR = [(17, 147), (20, 200), (27, 280), (40, 362)]
HALF_PLATE, HALF_FRONT = mm(22.0), mm(15.0)
HOLLOW = mm(4.0)


def _at(line, col):
    for (c0, r0), (c1, r1) in zip(line, line[1:]):
        if c0 <= col <= c1:
            t = (col - c0) / (c1 - c0) if c1 != c0 else 0.0
            return r0 + (r1 - r0) * t
    return line[0][1] if col < line[0][0] else line[-1][1]


def _ring(col, half, top_row, bottom_row):
    return mesh.rounded_rect(Y(col), half, Z(bottom_row), Z(top_row), mm(9.0), mm(9.0))


def _butt(bm):
    cols = [60, 100, 142, 200, 260, 320, 380, 420, 450, 475, 499]
    rings = []
    plate = mesh.rounded_rect(0.0, HALF_PLATE, Z(362), Z(147), mm(9.0), mm(9.0))
    rings.append([(x, Y(_rear_col(z)) - HOLLOW * (1.0 - min(1.0, (x / HALF_PLATE) ** 2)), z)
                  for x, _, z in plate])
    for c in cols:
        t = (c - 17) / (499 - 17)
        half = HALF_PLATE + (HALF_FRONT - HALF_PLATE) * t
        top, bottom = _at(TOP, c), _at(BOTTOM, c)
        rings.append(_ring(c, half, top, bottom))
    mesh.loft(bm, rings)


def _rear_col(z):
    rows = [(r, c) for c, r in REAR]
    for (r0, c0), (r1, c1) in zip(rows, rows[1:]):
        z0, z1 = Z(r0), Z(r1)
        if z1 <= z <= z0:
            t = (z0 - z) / (z0 - z1) if z0 != z1 else 0.0
            return c0 + (c1 - c0) * t
    return REAR[0][0] if z > Z(REAR[0][1]) else REAR[-1][0]


def build():
    return finish(part("FAL_Butt", "Stock_Fixed", _butt, "FAL_Furniture"), mm(0.8), angle=40)
