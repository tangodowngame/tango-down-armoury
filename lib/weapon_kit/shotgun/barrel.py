from .. import mesh
from ..mesh import mm_ as mm
from . import BORE_R, SEGS

COIL = mm(5.0)


def turned(bm, y, z, bore_r, outer, segs=SEGS):
    """A bored tube turned about the line at height z: `outer` is its (distance forward of y,
    radius) profile, from the rear."""
    profile = [(outer[0][0], bore_r)] + list(outer) + [(outer[-1][0], bore_r)]
    mesh.lathe(bm, profile, (0.0, y, z), (0, -1, 0), segs, closed=True)


def magazine_tube(bm, y_rear, y_front, z, r, wall, nose, depth=mm(90), segs=SEGS):
    """A magazine tube, open at the rear to `depth`. `nose` lists (distance back from the front,
    radius) down to the closed end."""
    length = y_rear - y_front
    mesh.lathe(bm, [(depth, 0.0), (depth, r - wall), (0.0, r - wall), (0.0, r - mm(0.4)),
                    (mm(0.4), r)] + [(length - d, nr) for d, nr in nose],
               (0.0, y_rear, z), (0, -1, 0), segs)


def recoil_spring(bm, y_front, y_rear, z, r_in, wire=mm(2.2), pitch=COIL, segs=14):
    """The spring round a magazine tube: one ridged sleeve, a crest to each coil."""
    n = int((y_rear - y_front) / pitch)
    ridges = [(0.0, r_in + wire)]
    for i in range(n):
        ridges += [(pitch * (i + 0.5), r_in + mm(1.1)), (pitch * (i + 1), r_in + wire)]
    mesh.lathe(bm, [(0.0, r_in + mm(0.2))] + ridges + [(ridges[-1][0], r_in + mm(0.2))],
               (0.0, y_front, z), (0, 1, 0), segs, closed=True)


def action_bars(bm, y_front, y_rear, z, x_in, thick, half_h):
    for side in (-1, 1):
        x0 = side * x_in
        x1 = side * (x_in + thick)
        mesh.box(bm, (min(x0, x1), y_front, z - half_h), (max(x0, x1), y_rear, z + half_h))
