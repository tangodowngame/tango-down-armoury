"""The milled receiver with its lightening cuts, the smooth top cover and the bolt carrier."""
from weapon_kit import mesh
from weapon_kit.ak import cover as ak_cover
from weapon_kit.ak import controls
from weapon_kit.shapes import crease, side_slab, stud, turned

from . import frame, shading
from .frame import BORE_Z, LEAN, P, Y, Z, made, mm, pts

# column, floor row, roof row, from the rear
BODY = [(543.5, 203.5, 107), (640, 199, 107), (760, 195.2, 107), (815, 194.4, 107), (872, 193, 107),
        (880, 187.6, 107), (889, 187.4, 107), (897, 187.2, 100.5), (1092.2, 183.4, 100.5),
        (1092.6, 183.4, 77.5), (1135, 182.4, 77.5)]
CHAMFER = (mm(1.7), mm(3.0))
FLOOR = 150
SHELF = 118
LIGHTENING = [(941.5, 129, 4.8), (1129, 123, 4.8), (1129, 166.5, 4.8), (941.5, 172, 4.8)]
LIGHTENING_DEPTH = mm(3.4)
WELL = (864.0, 1027.0)
STOP_DENTS = ((886, 149), (886, 173.3))
PINS = ((735, 178, 2.4), (825, 162, 2.4), (858.5, 170, 2.4))
SMALL_PIN = (778.5, 174, 1.9)
LEFT_STEP = (1007.0, 92.0)  # where the left wall rises beside the cover
LEFT_LEDGE = 122.5
LOOP = (577, 150)

COVER = ak_cover.Cover(Z(34.5), Y(1085), P(609, 34.5), Y(548.0))
# the port and the slot behind it that the handle runs back in, which the selector closes
PORT = [(716, 120, 0), (716, 113, 0), (747, 83.5, 2), (902.5, 83.5, 0), (905.5, 70, 3), (916, 55.5, 5),
        (1095, 55.5, 0), (1095, 120, 0)]

CARRIER = (1075.5, 800.0)
HANDLE = (1079.5, 88.5)


def _section(y, foot, top, half, lean):
    a, b = CHAMFER
    e = mm(0.9)
    side = [(half - a, foot), (half, foot + b), (half, top - e), (half - e, top)]
    ring = side + [(-x, z) for x, z in reversed(side)]
    return [(x, y - lean * (top - z), z) for x, z in ring]


def _receiver(bm):
    half = frame.RECEIVER
    mesh.loft(bm, [_section(Y(c), Z(foot), Z(top), half, LEAN if i == 0 else 0.0)
                   for i, (c, foot, top) in enumerate(BODY)])
    c, r = LEFT_STEP
    side_slab(bm, 1, pts([(c, 103, 0), (c, r, 1.2), (1100, r, 0), (1100, 103, 0)]), frame.CHANNEL, half)
    # the lug at the back that the cover's end sits against
    mesh.slab(bm, pts([(538, 112, 0), (538.5, 99, 1.4), (546, 98.5, 1.4), (549, 112, 0)]), -mm(8), mm(8), mm(0.8),
              steps=1)


def _receiver_cuts(bm):
    half = frame.RECEIVER
    mesh.box(bm, (-frame.CHANNEL, Y(1091), Z(SHELF)), (frame.CHANNEL, Y(566), Z(60)))
    mesh.box(bm, (-frame.WELL, Y(1090), Z(FLOOR)), (frame.WELL, Y(568), Z(SHELF - 4)))
    mesh.box(bm, (-frame.WELL, Y(WELL[1]), Z(230)), (frame.WELL, Y(WELL[0]), Z(FLOOR - 6)))
    # room behind the well for the magazine's back lug
    mesh.box(bm, (-mm(12.6), Y(869), Z(168)), (mm(12.6), Y(856), Z(FLOOR - 30)))
    mesh.box(bm, (-mm(7.0), Y(869), Z(230)), (mm(7.0), Y(856), Z(166)))
    mesh.box(bm, (-mm(4.2), Y(763), Z(230)), (mm(4.2), Y(706), Z(FLOOR - 6)))
    for s in (1, -1):
        mesh.flared_cut(bm, pts(LIGHTENING), s * (half - LIGHTENING_DEPTH), s * half, mm(0.9), steps=2, segs=5)
    # the left side steps in along its whole length level with the bore
    mesh.box(bm, (half - mm(0.8), Y(1140), Z(LEFT_LEDGE)), (half + mm(4), Y(530), Z(60)))
    for c, r in STOP_DENTS:
        bow = [(k, 2.9 * (1 - (k / 12) ** 2)) for k in (-12, -8.5, -4.5, 0, 4.5, 8.5, 12)]
        lens = [(c + k, r - d, 0) for k, d in bow] + [(c + k, r + d, 0) for k, d in bow[-2:0:-1]]
        side_slab(bm, -1, pts(lens), half - mm(1.2), half + mm(3))


def _pins(bm):
    for s in (1, -1):
        for c, r, size in PINS:
            stud(bm, s, frame.RECEIVER, P(c, r), mm(size), mm(1.05), 12)
    c, r, size = SMALL_PIN
    stud(bm, -1, frame.RECEIVER, P(c, r), mm(size), mm(1.05), 10)


def _loop(bm):
    """The rear sling loop, on the left behind the selector's axle."""
    x = frame.RECEIVER
    c, r = LOOP
    side_slab(bm, 1, pts([(c - 9, r - 9, 2.5), (c + 9, r - 9, 2.5), (c + 9, r + 6, 2.5), (c - 9, r + 6, 2.5)]),
              x - mm(1.5), x + mm(3.4), mm(0.8))
    bow = mesh.fillet(pts([(c - 4, r - 1, 0), (c - 17, r + 21, 5), (c - 17, r + 41, 3.6), (c + 17, r + 41, 3.6),
                           (c + 17, r + 21, 5), (c + 4, r - 1, 0)]), 0.0, segs=4, closed=False)
    top = P(c, r)[1]
    mesh.sweep(bm, [(x + mm(1.9) + (top - z) * 0.12, y, z) for y, z in bow], mm(1.4), 8)


def _cover_cuts(bm):
    COVER.hollow(bm)
    side_slab(bm, -1, pts(PORT), mm(3), mm(30), segs=4)
    c, r = LEFT_STEP
    side_slab(bm, 1, pts([(c - 1, 118, 0), (c - 1, r - 0.4, 1.2), (1100, r - 0.4, 0), (1100, 118, 0)]), mm(8), mm(30))


def _carrier(bm):
    controls.carrier(bm, Y(CARRIER[0]), Y(CARRIER[1]), BORE_Z, P(*HANDLE))


def _carrier_cuts(bm):
    # the groove along its shoulder that the receiver's rail runs in
    y0, y1 = Y(1100), Y(735)
    mesh.box(bm, (-mm(20), y0, BORE_Z + mm(9.6)), (-mm(12.9), y1, BORE_Z + mm(10.8)))
    # the breech stands in its front end
    turned(bm, [(y0, mm(10.7)), (Y(1053), mm(10.7))], BORE_Z, 24)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.35, angle=50, segments=1, cut=_receiver_cuts)
    crease(made("ReceiverPins", _pins, shading.CARRIER, 0.2, angle=179, segments=1), 40)
    crease(made("SlingLoop", _loop, steel, 0.25, angle=179, segments=1), 50)
    made("TopCover", COVER.build, steel, 0.25, angle=60, segments=1, cut=_cover_cuts,
         merge=mm(0.15))
    made("CoverCatch", lambda bm: ak_cover.catch(bm, P(550, 75.5)), steel, 0.2, segments=1)
    crease(made("BoltCarrier", _carrier, shading.CARRIER, 0.3, (0.0, Y(CARRIER[0]), BORE_Z), segments=1,
                cut=_carrier_cuts), 45)
