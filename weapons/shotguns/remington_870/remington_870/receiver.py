import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm
from .shading import name

OUTLINE = (
    (831, 50), (845, 43), (862, 35), (885, 29), (905, 24), (925, 21), (950, 19),
    (1000, 17.5), (1100, 16.5), (1322, 16.5), (1322, 159), (858.5, 159),
)
ROOF_R = mm(12.0)
FLOOR_R = mm(2.0)
STATIONS = (833, 838, 845, 852, 858.5, 866, 875, 885, 895, 905, 915, 925, 937, 950, 975,
            1000, 1050, 1100, 1322)
PORT_R = 29.0
LOADING = (1108, 1304)
LOADING_HALF = mm(11.8)
LOADING_DEPTH = mm(22.0)
PINS = ((882, 132), (1010, 131))
PIN_R = mm(2.4)

PLATE = ((848, 150), (1106, 150), (1100, 163), (1085, 171), (1065, 180), (1045, 188),
         (1025, 192), (1006, 200), (992, 172), (872, 172), (850, 165))
PLATE_HALF = mm(12.0)
GUARD = ((853, 160), (850, 180), (857, 205), (868, 222), (885, 231), (905, 235), (925, 236),
         (950, 233), (965, 230), (985, 221), (1000, 210), (1010, 196), (1013, 170),
         (994, 170), (988, 195), (980, 210), (965, 220), (950, 224), (925, 226), (905, 221),
         (887, 212), (880, 190), (874, 168), (866, 162))
GUARD_HALF = mm(4.5)
TRIGGER_LINE = ((891, 160), (892, 175), (896, 190), (901, 205), (906, 219))
TRIGGER_WIDTHS = (mm(5.5), mm(5.0), mm(4.2), mm(3.4), mm(2.6))
RELEASE = ((1018, 176), (1046, 176), (1050, 184), (1040, 190), (1020, 188))


def _stadium(c0, c1, r0, r1, r):
    pts = []
    cz = (r0 + r1) / 2
    for i in range(9):
        a = math.pi * (0.5 + i / 8)
        pts.append(P(c0 + r + r * math.cos(a),
                     cz - r * math.sin(a)))
    for i in range(9):
        a = math.pi * (-0.5 + i / 8)
        pts.append(P(c1 - r + r * math.cos(a),
                     cz - r * math.sin(a)))
    return pts


def _along(line, col):
    for (c0, r0), (c1, r1) in zip(line, line[1:]):
        if c0 <= col <= c1:
            return r0 + (r1 - r0) * (col - c0) / (c1 - c0)
    return line[-1][1]


def _receiver(bm):
    top = OUTLINE[:10]
    (rc0, rr0), (rc1, rr1) = OUTLINE[0], OUTLINE[-1]
    rings = []
    for c in STATIONS:
        t = _along(top, c)
        b = rr0 + (rr1 - rr0) * (c - rc0) / (rc1 - rc0) if c < rc1 else rr1
        rings.append(mesh.rounded_rect(Y(c), frame.RECEIVER_HALF, Z(b), Z(t), FLOOR_R, ROOF_R))
    mesh.loft(bm, rings)


def _pins(bm):
    h = frame.RECEIVER_HALF
    for c, r in PINS:
        y, z = P(c, r)
        for side in (-1, 1):
            mesh.lathe(bm, [(0.0, PIN_R), (mm(3.0), PIN_R), (mm(3.6), PIN_R * 0.8),
                            (mm(4.2), PIN_R * 0.35), (mm(4.2), 0.0)],
                       (side * (h - mm(3.0)), y, z), (side, 0, 0), 12)


def _receiver_cuts(bm):
    c0, c1, r0, r1 = frame.EJECTION_PORT
    h = frame.RECEIVER_HALF
    mesh.prism(bm, _stadium(c0, c1, r0, r1, PORT_R), -h - mm(1.0), -h + mm(9.0))
    b = frame.RECEIVER_BOTTOM_Z
    mesh.box(bm, (-LOADING_HALF, Y(LOADING[1]), b - mm(1.0)),
             (LOADING_HALF, Y(LOADING[0]), b + LOADING_DEPTH))


def _plate(bm):
    mesh.slab(bm, [P(c, r) for c, r in PLATE], -PLATE_HALF, PLATE_HALF, mm(2.0))


def _guard(bm):
    mesh.prism(bm, [P(c, r) for c, r in GUARD], -GUARD_HALF, GUARD_HALF)


def _trigger(bm):
    pts = [P(c, r) for c, r in TRIGGER_LINE]
    mesh.prism(bm, mesh.strip(pts, list(TRIGGER_WIDTHS)), -mm(3.0), mm(3.0))


def _safety(bm):
    y, z = frame.SAFETY
    w = PLATE_HALF + mm(1.8)
    mesh.cylinder(bm, (-w, y, z), (w, y, z), frame.SAFETY_R, 16)


def _release(bm):
    mesh.prism(bm, [P(c, r) for c, r in RELEASE], PLATE_HALF - mm(1.5), PLATE_HALF + mm(2.5))


def _bolt(bm):
    c0, c1, r0, r1 = frame.BOLT
    mesh.box(bm, (-frame.BOLT_HALF, Y(c1), Z(r1)), (frame.BOLT_HALF, Y(c0), Z(r0)))


def _carrier(bm):
    b = frame.RECEIVER_BOTTOM_Z + mm(7.0)
    w = LOADING_HALF - mm(1.5)
    mesh.box(bm, (-w, Y(LOADING[1] - 8), b), (w, Y(LOADING[0] + 4), b + mm(2.5)))


def build():
    steel, alloy = name("Steel"), name("Alloy")
    receiver = finish(part("R870_Receiver", "Base", _receiver, steel), mm(0.5),
                      cut=_receiver_cuts)
    pins = finish(part("R870_Pins", "Base", _pins, steel), mm(0.2))
    plate = finish(part("R870_TriggerPlate", "Base", _plate, alloy), mm(0.5))
    guard = finish(part("R870_Guard", "Base", _guard, alloy), mm(1.0))
    trigger = finish(part("R870_Trigger", "Base", _trigger, steel,
                          origin=(0.0,) + frame.TRIGGER_PIVOT), mm(0.5))
    safety = finish(part("R870_Safety", "Base", _safety, steel,
                         origin=(0.0,) + frame.SAFETY), mm(0.6))
    release = finish(part("R870_ActionRelease", "Base", _release, steel,
                          origin=(PLATE_HALF,) + frame.ACTION_RELEASE), mm(0.4))
    bolt = finish(part("R870_Bolt", "Base", _bolt, steel, origin=frame.BOLT_PIVOT), mm(0.6))
    carrier = finish(part("R870_Carrier", "Base", _carrier, steel, origin=frame.CARRIER_PIVOT),
                     mm(0.4))
    return receiver, pins, plate, guard, trigger, safety, release, bolt, carrier
