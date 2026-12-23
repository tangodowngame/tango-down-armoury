from .. import mesh
from ..mesh import mm_ as mm

BORE_DEPTH = mm(60)
SLOTS = 6
SLOT_WIDTH = mm(4.6)
TEETH = 12


def barrel(bm, f, y, z, length, bore, r, taper):
    """y is the muzzle, `taper` the (y, radius) stations up to the ring ahead of the sight block,
    which stands where `f` puts it."""
    at = lambda col: f.Y(col) - y
    mesh.lathe(bm, [(BORE_DEPTH, 0), (BORE_DEPTH, bore), (mm(1.2), bore), (0, bore + mm(1.0)),
                    (0, r - mm(0.6)), (mm(0.6), r)]
               + [(ty - y, tr) for ty, tr in taper]
               + [(at(243), mm(9.4)), (at(245.5), mm(10.3)), (at(257), mm(10.3)),
                  (at(260), mm(9.4)), (at(260.5), mm(8.6)), (at(300), mm(8.6)),
                  (length, mm(8.6)), (length, 0)],
               (0, y, z), (0, 1, 0), 20)


def flash_hider(bm, y, z, r, length, bore, steps):
    """`steps` are the six stations behind the slots where its two shallow waists start and end."""
    a, b, c, d, e, g = steps
    socket = a + (b - a) * 2
    mesh.lathe(bm, [(0, bore + mm(0.8)), (0, r - mm(2.2)), (mm(0.8), r - mm(0.9)),
                    (mm(2.6), r - mm(0.25)), (mm(5), r), (a, r), (b, r - mm(0.55)),
                    (c, r - mm(0.55)), (d, r - mm(0.2)), (e, r - mm(0.2)),
                    (g, r), (length - mm(5.0), r), (length - mm(1.6), r - mm(1.2)),
                    (length, r - mm(3.0)), (length, mm(6.6)), (socket, mm(6.6)),
                    (socket, bore), (mm(0.8), bore)],
               (0, y, z), (0, 1, 0), 24, closed=True)


def flash_hider_cuts(bm, y, z, r, length, y0, y1):
    """Six oval slots from y0 to y1, the two notches in the rim and the serrated rear collar."""
    w = SLOT_WIDTH / 2
    slot = mesh.fillet([(y0, -w * 0.5, mm(1.1)), (y0 + mm(7), -w, mm(9)), (y1 - mm(7), -w, mm(9)),
                        (y1, -w * 0.5, mm(1.1)), (y1, w * 0.5, mm(1.1)), (y1 - mm(7), w, mm(9)),
                        (y0 + mm(7), w, mm(9)), (y0, w * 0.5, mm(1.1))], 0.0, 3)

    def turned(degrees):
        return mesh.transformed(bm, mesh.about((0, 0, z), (0, 1, 0), degrees))
    for k in range(SLOTS):
        with turned(360.0 * k / SLOTS):
            mesh.prism(bm, [(sy, z + sz) for sy, sz in slot], mm(4.6), mm(14))
    for degrees in (30.0, 210.0):
        with turned(degrees):
            notch = [(y - mm(2), -mm(2.4), 0), (y + mm(3.2), -mm(2.4), mm(1.6)),
                     (y + mm(3.2), mm(2.4), mm(1.6)), (y - mm(2), mm(2.4), 0)]
            mesh.prism(bm, mesh.fillet([(ny, z + nz, k) for ny, nz, k in notch], 0.0, 3),
                       mm(5.0), mm(14))
    rear = y + length
    for k in range(TEETH):
        with turned(360.0 * (k + 0.5) / TEETH):
            top = z + r + mm(0.3)
            mesh.cylinder(bm, (0, rear - mm(5.4), top), (0, rear + mm(1), top - mm(2.6)),
                          mm(1.2), 4)
