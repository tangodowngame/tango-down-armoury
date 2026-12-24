"""A sight mount that saddles a carry handle: a level seat on a clamp that follows the
handle's top, with jaws down its sides and cross bolts through them."""
from . import mesh
from .mesh import mm_ as mm


def saddle(bm, ends, half, seat, seat_z, wall=mm(3.0), plate=mm(2.6), jaw=mm(9.0), bolts=(),
           bite=mm(0.05)):
    """ends: ((y, handle top z), (y, handle top z)); half is the handle's half width; seat is
    (y0, y1, half width) of the flat the sight's foot stands on, at seat_z."""
    inner, outer = half - bite, half + wall
    c = mm(1.4)
    rings = []
    for y, top in ends:
        z = top - bite
        rings.append([(x, y, h) for x, h in (
            (-outer, z - jaw), (-inner, z - jaw), (-inner, z), (inner, z), (inner, z - jaw),
            (outer, z - jaw), (outer, z + plate - c), (outer - c, z + plate),
            (-outer + c, z + plate), (-outer, z + plate - c))])
    mesh.loft(bm, rings)
    (y0, t0), (y1, t1) = ends
    s0, s1, w = seat

    def top(y):
        return t0 + (t1 - t0) * (y - y0) / (y1 - y0)
    foot = [(s0 - mm(5), top(s0 - mm(5)) + mm(1)), (s1 + mm(5), top(s1 + mm(5)) + mm(1)),
            (s1 + mm(5), top(s1 + mm(5)) + plate + mm(0.3)), (s1, seat_z), (s0, seat_z),
            (s0 - mm(5), top(s0 - mm(5)) + plate + mm(0.3))]
    mesh.prism(bm, foot, -w, w)
    for y in bolts:
        z = top(y) - jaw * 0.55
        for side, r in ((-1, mm(4.0)), (1, mm(3.0))):
            mesh.lathe(bm, [(0, 0), (0, r), (mm(2.2), r), (mm(2.8), r - mm(0.6)), (mm(2.8), 0)],
                       (side * (outer - mm(0.4)), y, z), (side, 0, 0), 10)
