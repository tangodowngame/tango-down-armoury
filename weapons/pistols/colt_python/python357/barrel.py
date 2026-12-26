"""The barrel: a round tube with a ventilated rib along its top and a full-length lug below, in which the
ejector rod lies. All of it runs back into the frame as a plain round shank."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fine_cut, fuse
from weapon_kit.pistol.curve import curve
from weapon_kit.revolver import polish

from . import frame, shading
from .frame import MM, P, TUBE_R, Y, Z, made, mm

JOINT = 243.0  # where the barrel meets the frame
BORE = 4.5
RIB, STRIP = 4.1, 3.6  # half widths of the rib and of the sloping strip on top of it
STRIP_FRONT, STRIP_REAR = (66.0, 17.8), (243.0, 22.8)
LUG = ((4.55, 84.5), (5.6, 85.9), (6.5, 88.4), (7.05, 91.8), (7.3, 96.0), (7.3, 100.4), (7.0, 104.6), (6.3, 108.4), (5.2, 111.4), (3.7, 113.6), (1.9, 114.7), (0.0, 115.0))
# the lug's front end: (column, how much of its full section stands there)
LUG_FRONT = ((11.0, 0.80), (11.6, 0.885), (13.2, 0.95), (15.6, 0.985), (19.0, 1.0))
LUG_ROW = 97.0
SLOTS = ((35.0, 97.0), (157.0, 219.5))
SLOT_ROWS = (30.6, 37.4)
CUT = ((250, 86.6), (190, 86.6), (187.2, 85.2), (152, 85.2), (148.4, 85.8), (145.4, 87.8), (143.6, 90.8), (143.0, 95.5), (143.6, 100.2), (145.4, 103.2), (148.4, 105.2), (152, 105.8), (187.2, 105.8), (190, 104.0), (250, 104.0))
CUT_IN = -3.6
SIGHT = ((18, 25), (18, 15.4), (18.8, 11.6), (21, 8.6), (24.6, 7.0), (29, 6.5), (34, 6.7), (40, 8.0), (50, 10.9), (62, 14.3), (65.2, 15.6), (66, 17.4), (66, 25))
SIGHT_HALF = 1.6


def strip_top(col):
    (c0, r0), (c1, r1) = STRIP_FRONT, STRIP_REAR
    return r0 + (r1 - r0) * (col - c0) / (c1 - c0)


def _both(half):
    return [*half, *((-x, r) for x, r in reversed(half) if x > 0)]


def _along(bm, half, col0, col1):
    """A section run along the gun; its rows may be given for each end."""
    ends = [(c, _both(half(c) if callable(half) else half)) for c in (col0, col1)]
    mesh.loft(bm, [[(mm(x), Y(c), Z(r)) for x, r in ring] for c, ring in ends])


def _strip(bm):
    def half(col):
        top = strip_top(col)
        return [(STRIP - 0.35, top), (STRIP, top + 0.35 * MM), (STRIP, 27.0)]
    _along(bm, half, 14.7, JOINT)


def _rib(bm):
    _along(bm, [(RIB - 0.25, 24.5), (RIB, 24.5 + 0.25 * MM), (RIB, 37.8), (4.35, 39.6), (4.9, 41.4), (5.4, 43.4), (5.4, 52)], 12.8, JOINT)


def _tube(bm):
    long = Y(JOINT) - Y(10.6)
    mesh.lathe(bm, [(0.0, mm(TUBE_R - 0.7)), (mm(0.2), mm(TUBE_R - 0.2)), (mm(0.7), mm(TUBE_R)), (long, mm(TUBE_R))], (0, Y(10.6), frame.BORE_Z), (0, 1, 0), 40)


def _lug(bm):
    half = [(3.0, 76.0), *LUG[:-1]]
    rings = []
    for col, k in (*LUG_FRONT, (JOINT, 1.0)):
        ring = [*_both(half)[:len(half)], (0.0, LUG[-1][1]), *_both(half)[len(half):]]
        rings.append([(mm(x * k), Y(col), Z(LUG_ROW + (r - LUG_ROW) * k)) for x, r in ring])
    mesh.loft(bm, rings)


def _slots(bm):
    for c0, c1 in SLOTS:
        mesh.box(bm, (-mm(20), Y(c0), Z(SLOT_ROWS[1])), (mm(20), Y(c1), Z(SLOT_ROWS[0])))


def _rod_cut(bm):
    mesh.prism(bm, [P(*p) for p in CUT], mm(CUT_IN), mm(20))


def _crown(bm):
    """The barrel proper stands out of its shroud at the muzzle, its lip rounded."""
    line = [(0.0, 5.9), (0.25, 6.6), (0.8, 7.0), (1.5, 7.15), (6.0, 7.15)]
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in line], (0, frame.MUZZLE_Y, frame.BORE_Z), (0, 1, 0), 28)


def _shank(bm):
    mesh.lathe(bm, [(0.0, mm(6.4)), (Y(frame.BREECH_COL) - Y(240) - mm(0.3), mm(6.4)), (Y(frame.BREECH_COL) - Y(240), mm(6.1))],
               (0, Y(240), frame.BORE_Z), (0, 1, 0), 20)


def _bore(bm):
    long = frame.BARREL * 1000
    line = [(-3.0, 6.0), (0.0, 5.3), (0.8, BORE), (long - 5.0, BORE), (long, 5.1), (long + 3, 5.4)]
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in line], (0, frame.MUZZLE_Y, frame.BORE_Z), (0, 1, 0), 20)


def _sight(bm):
    top = curve(SIGHT[1:-2], 0.08, 0.0)
    mesh.slab(bm, [P(*p[:2]) for p in (SIGHT[0], *top, *SIGHT[-2:])], -mm(SIGHT_HALF), mm(SIGHT_HALF), mm(0.2), steps=1)


def build():
    barrel = made("Barrel", fuse(_tube, _rib, _strip, _lug, _crown, _shank), shading.BLUE, 0.2, (0.0, frame.MUZZLE_Y, frame.BORE_Z),
                  angle=TURNED, segments=1)
    for cut in (_slots, _rod_cut, _bore):
        fine_cut(barrel, cut)
    polish(barrel, 28)
    made("FrontSight", _sight, shading.SIGHT, 0.2, angle=TURNED, segments=1, parent=barrel)
