"""The receiver between its side plates, the rail that carries the scope, and the frame in front: a top and a
bottom rail joined by the block the barrel hangs in. Every screw in them is here too."""
from weapon_kit import mesh
from weapon_kit.shapes import side_slab, stud

from . import frame, shading
from .frame import P, PLATE, REAR_PLATE, RECEIVER_FOOT, WINDOW, Y, Z, made, mm, pts

GROOVES = [(459.5, 815.0, 151.0, 161.0), (459.5, 815.0, 174.0, 184.0)]
SLOT = (472.0, 761.0, 191.3, 210.7)  # that the cocking handle runs in
SLOT_DEEP = 5.2
PORT = (218.0, 336.5, 165.0, 193.4)
BASE_RECESS = [(571, 118, 0), (571, 135.4, 0), (575.5, 139.6, 0), (781, 139.6, 1.6), (784, 134, 0), (784, 118, 0)]
SCREW = 4.4
# the screws' (column, row, half width there); each shows on both sides
SCREWS = [(95.2, 228.0, REAR_PLATE), (401.0, 139.6, PLATE), (549.0, 138.6, PLATE), (548.0, 228.4, PLATE), (802.0, 138.0, PLATE),
          (1326.0, 136.0, 16.0), (1327.0, 245.0, 16.0)]
SUNK = 0.35  # how far a screw's head lies below the plate, in mm

RAIL_ROWS, RAIL_HALF = (128.3, 158.2), 11.0


def _long(line, r):
    c0, c1, r0, r1 = line
    return pts([(c0, r0, r), (c1, r0, r), (c1, r1, r), (c0, r1, r)])


def screw_holes(bm, wanted):
    for c, r, x in SCREWS:
        if wanted(c):
            for side in (1, -1):
                mesh.cylinder(bm, (side * mm(x - 3.2), *P(c, r)), (side * mm(x + 3), *P(c, r)), mm(SCREW), 16)


def _receiver(bm):
    mesh.slab(bm, pts([(75, 149, 0.6), (392, 149, 0), (392, RECEIVER_FOOT, 0), (75, RECEIVER_FOOT, 0.6)]), -mm(REAR_PLATE), mm(REAR_PLATE), mm(0.5), steps=1, segs=1)
    mesh.slab(bm, pts([(386, 129, 0), (831, 129, 0.6), (831, RECEIVER_FOOT + 1.4, 0.6), (386, RECEIVER_FOOT + 1.4, 0)]), -mm(PLATE), mm(PLATE), mm(0.4), steps=1, segs=1)
    # its end plate, behind the side plates
    mesh.slab(bm, pts([(71.9, 151.5, 0.6), (90, 151.5, 0), (90, 237.4, 0), (71.9, 237.4, 0.6)]), -mm(16.8), mm(16.8), mm(0.6), steps=1, segs=1)
    mesh.slab(bm, pts([(379, 131.5, 0), (392, 131.5, 0), (392, 156, 0), (379, 156, 0)]), -mm(17.2), mm(17.2), mm(0.6), steps=1, segs=1)
    mesh.slab(bm, pts([(820, 131.5, 0), (838, 131.5, 0.8), (838, 212, 0), (820, 212, 0)]), -mm(15.2), mm(15.2), mm(0.8), steps=1, segs=1)


def _way(bm):
    """Where the bolt runs, and the top of the magazine's well."""
    mesh.box(bm, (-mm(14.6), Y(372), Z(203.5)), (mm(14.6), Y(77.5), Z(162)))


def _well(bm):
    mesh.box(bm, (-mm(frame.WELL_HALF), Y(frame.WELL[1]), Z(250)), (mm(frame.WELL_HALF), Y(frame.WELL[0]), Z(196)))


def _lines(bm):
    """The long grooves in both side plates."""
    for side in (1, -1):
        for g in GROOVES:
            side_slab(bm, side, _long(g, 3.0), mm(PLATE - 0.9), mm(40), segs=4)


def _cuts(bm):
    mesh.prism(bm, mesh.fillet(_long(PORT, 2.6), 0.0, segs=4), -mm(40), -mm(10))
    c0, c1 = WINDOW
    for side in (1, -1):
        side_slab(bm, side, pts([(c0, 157, 0), (c1, 157, 3.2), (c1, 204, 3.2), (c0, 204, 0)]), mm(8), mm(40), segs=4)
        side_slab(bm, side, _long(SLOT, 5.6), mm(PLATE - SLOT_DEEP), mm(40), segs=5)
        side_slab(bm, side, pts(BASE_RECESS), mm(17.2), mm(40))
    screw_holes(bm, lambda c: c < 900)
    mesh.cylinder(bm, (0, Y(60), Z(222)), (0, Y(142), Z(222)), mm(4.6), 16)


def _base(bm):
    """The scope's base: a dovetailed rail on a block whose skirts lie in the side plates."""
    side = [(8.0, 114.0), (8.0, 109.6), (10.4, 107.6), (10.4, 104.8), (9.9, 104.0)]
    sec = [(mm(x), Z(r)) for x, r in side]
    mesh.extrude_y(bm, sec + [(-x, z) for x, z in reversed(sec)], Y(737.0), Y(529.0))
    mesh.prism(bm, [P(529, 112), P(752, 112), P(771, 119.5), P(771, 124), P(529, 124)], -mm(13.4), mm(13.4))
    mesh.slab(bm, pts([(527.4, 120, 0), (771, 120, 0), (784.4, 128.2, 0), (784.4, 134, 0), (572, 134, 0), (572, 130.4, 0), (527.4, 130.4, 0)]), -mm(17), mm(17), 0.0, steps=1, segs=1)
    skirt = [(527.4, 120, 0), (771, 120, 0), (784.4, 128.2, 0), (784.4, 134, 0), (780.8, 138.8, 1.5), (576, 138.8, 0), (572, 134.6, 0), (572, 130.4, 0), (527.4, 130.4, 0)]
    for side in (1, -1):
        side_slab(bm, side, pts(skirt), mm(16.4), mm(18.8), mm(0.6), segs=2)


def _base_cuts(bm):
    for c0, c1 in ((543.0, 550.5), (721.0, 729.0)):
        mesh.box(bm, (-mm(20), Y(c1), Z(108.8)), (mm(20), Y(c0), Z(98)))
    mesh.prism(bm, [P(737.5, 103), P(760, 103), P(760, 117.6), P(752, 112.6)], -mm(20), mm(20))


def _frame(bm):
    top, foot = RAIL_ROWS
    side = [(RAIL_HALF - 4.2, foot), (RAIL_HALF, 151.4), (RAIL_HALF, top + 1.2), (RAIL_HALF - 0.7, top)]
    sec = [(mm(x), Z(r)) for x, r in side]
    mesh.extrude_y(bm, sec + [(-x, z) for x, z in reversed(sec)], Y(1338.8), Y(831.3))
    # the bottom rail runs back into the fore-end
    low = [(8.2, 265.4), (12.4, 258.6), (12.4, 221.6), (11.6, 220.2)]
    sec = [(mm(x), Z(r)) for x, r in low]
    mesh.extrude_y(bm, sec + [(-x, z) for x, z in reversed(sec)], Y(1341), Y(1262))
    mesh.slab(bm, pts([(1307.5, 130.6, 0), (1340.4, 130.6, 0.8), (1340.4, 250, 0), (1307.5, 250, 0)]), -mm(10.4), mm(10.4), mm(0.5), steps=1, segs=1)
    for side in (1, -1):
        side_slab(bm, side, pts([(1310, 126, 0.6), (1342.6, 126, 0.6), (1342.6, 255.4, 1.2), (1310, 255.4, 1.2)]), mm(10.2), mm(16.0), mm(0.6), segs=2)


def _screws(bm):
    for c, r, x in SCREWS:
        for side in (1, -1):
            top = x - SUNK
            at = (side * mm(top - 1.6), *P(c, r))
            mesh.lathe(bm, [(-mm(2.2), mm(SCREW - 0.25)), (mm(1.3), mm(SCREW - 0.25)), (mm(1.6), mm(SCREW - 0.6)), (mm(1.6), mm(1.75)), (mm(0.4), mm(1.6)), (mm(0.4), 0.0)], at, (side, 0, 0), 12)


def _deflector(bm):
    """The block behind the window that turns the empty cases away, and the button under it."""
    side_slab(bm, -1, pts([(339, 211, 0.8), (381.6, 211, 0.8), (381.6, 230.6, 0.8), (339, 230.6, 1.4)]), mm(REAR_PLATE - 1), mm(REAR_PLATE + 3.6), mm(1.0), steps=2)
    mesh.lathe(bm, [(-mm(2.4), mm(4.0)), (mm(1.4), mm(4.0)), (mm(1.9), mm(3.4))], (-mm(REAR_PLATE), *P(362.5, 229.6)), (-1, 0, 0), 16)
    for c in (344.8, 374.8):
        stud(bm, -1, mm(REAR_PLATE + 3.6), P(c, 218), mm(2.6), mm(1.3), 12)


def build():
    made("Receiver", _receiver, shading.PLATES, 0.3, segments=1, first=(_way, _well, _lines), cut=_cuts)
    made("ScopeBase", _base, shading.PLATES, 0.3, segments=1, cut=_base_cuts)
    made("Frame", _frame, shading.PLATES, 0.3, segments=1, cut=lambda bm: screw_holes(bm, lambda c: c > 900))
    made("Screws", _screws, shading.SCREWS, 0.15, angle=179, segments=1)
    made("Deflector", _deflector, shading.STEEL, 0.2, segments=1)
