from weapon_kit import mesh
from weapon_kit.scene import finish, part

from .frame import P, Y, Z, mm

HALF = mm(15.0)
WELL_HALF = mm(16.5)
FRAME_HALF = mm(13.5)
RING_HALF = mm(18.0)

UPPER = [(497, 100), (967, 100), (967, 190), (497, 205)]
COVER = [(573, 97), (962, 97), (962, 107), (573, 107)]
COVER_HALF = mm(12.0)
WELL = [(800, 192), (815, 168), (978, 166), (978, 240), (800, 240)]
LOWER = [(500, 200), (792, 206), (792, 229), (520, 228), (500, 216)]
SIGHT_RAMP = [(500, 100), (500, 86), (540, 82), (570, 92), (570, 100)]
SIGHT_POST = [(517, 86), (518, 62), (526, 62), (527, 86)]
RING = [(965, 94), (1042, 94), (1042, 182), (965, 182)]
PORT = [(842, 104, 6.0), (975, 104, 0.0), (975, 138, 0.0), (842, 138, 6.0)]
PORT_DEPTH = mm(10.0)
GROOVE = [(567, 155, 0.0), (765, 155, 2.4), (765, 166, 2.4), (567, 166, 0.0)]
GROOVE_DEPTH = mm(1.5)
PINS = [(545, 193, 3.0), (672, 197, 3.5), (755, 193, 3.5)]
BOSS = (789, 192, 9.0)
GUARD = [(688, 232), (690, 262), (704, 284), (730, 292), (755, 287), (767, 265), (770, 229)]
TRIGGER = [(712, 229), (705, 248), (707, 260), (711, 270), (716, 280)]
SELECTOR = (720, 202)
CATCH = [(803, 238), (822, 238), (820, 262), (806, 262)]
CATCH_PIVOT = (812, 238)
CARRIER = [(600, 104), (962, 104), (962, 136), (600, 136)]
CARRIER_HALF = mm(11.0)


def _pts(cols):
    return [P(c, r) for c, r in cols]


def _r(cols):
    return [P(c, r) + (mm(rad),) for c, r, rad in cols]


def _upper(bm):
    mesh.slab(bm, [p + (mm(3.0),) for p in _pts(UPPER)], -HALF, HALF, mm(1.5))


def _upper_cuts(bm):
    mesh.prism(bm, mesh.fillet(_r(PORT), 0.0), -HALF - mm(2.0), -HALF + PORT_DEPTH)
    mesh.prism(bm, mesh.fillet(_r(GROOVE), 0.0), -HALF - mm(2.0), -HALF + GROOVE_DEPTH)


def _fittings(bm):
    mesh.prism(bm, _pts(COVER), -COVER_HALF, COVER_HALF)
    mesh.slab(bm, [p + (mm(3.0),) for p in _pts(WELL)], -WELL_HALF, WELL_HALF, mm(1.5))
    mesh.slab(bm, [p + (mm(6.0),) for p in _pts(RING)], -RING_HALF, RING_HALF, mm(4.0))
    mesh.prism(bm, _pts(SIGHT_RAMP), -mm(8.0), mm(8.0))
    mesh.prism(bm, _pts(SIGHT_POST), -mm(3.0), mm(3.0))
    for c, r, rad in PINS:
        y, z = P(c, r)
        mesh.cylinder(bm, (-HALF - mm(1.0), y, z), (HALF + mm(1.0), y, z), mm(rad), 10)
    c, r, rad = BOSS
    y, z = P(c, r)
    mesh.cylinder(bm, (-WELL_HALF - mm(2.0), y, z), (-WELL_HALF + mm(1.0), y, z), mm(rad), 16)


def _lower(bm):
    mesh.slab(bm, [p + (mm(3.0),) for p in _pts(LOWER)], -FRAME_HALF, FRAME_HALF, mm(1.5))


def _guard(bm):
    mesh.sweep(bm, [(0.0,) + P(c, r) for c, r in GUARD], mm(2.2), 8)


def _trigger(bm):
    mesh.sweep(bm, [(0.0,) + P(c, r) for c, r in TRIGGER], mm(2.6), 6)


def _selector(bm):
    y, z = P(*SELECTOR)
    mesh.cylinder(bm, (HALF - mm(1.0), y, z), (HALF + mm(3.0), y, z), mm(6.0), 14)
    mesh.slab(bm, [(y - mm(2.0), z + mm(4.0), mm(2.0)), (y + mm(24.0), z + mm(3.0), mm(3.0)),
                   (y + mm(24.0), z - mm(3.0), mm(3.0)), (y - mm(2.0), z - mm(4.0), mm(2.0))],
              HALF + mm(2.0), HALF + mm(4.5), mm(0.8))
    mesh.cylinder(bm, (-HALF - mm(1.0), y, z), (-HALF + mm(1.0), y, z), mm(4.0), 12)


def _catch(bm):
    mesh.slab(bm, [p + (mm(2.0),) for p in _pts(CATCH)], -mm(7.0), mm(7.0), mm(1.0))


def _carrier(bm):
    mesh.slab(bm, [p + (mm(3.0),) for p in _pts(CARRIER)], -CARRIER_HALF, CARRIER_HALF,
              mm(1.0))


def _cocking_handle(bm):
    y, z = Y(930), Z(150)
    mesh.cylinder(bm, (HALF - mm(1.0), y, z), (HALF + mm(14.0), y, z), mm(3.5), 8)
    mesh.slab(bm, [(y - mm(14.0), z + mm(5.0), mm(2.0)), (y + mm(4.0), z + mm(5.0), mm(2.0)),
                   (y + mm(4.0), z - mm(5.0), mm(2.0)), (y - mm(14.0), z - mm(5.0), mm(2.0))],
              HALF + mm(10.0), HALF + mm(18.0), mm(1.0))


def build():
    up = finish(part("FAL_Receiver", "Base", _upper, "FAL_Steel"), mm(0.6), cut=_upper_cuts)
    finish(part("FAL_ReceiverFittings", "Base", _fittings, "FAL_Steel"), mm(0.6))
    finish(part("FAL_TriggerFrame", "Base", _lower, "FAL_Steel"), mm(0.6))
    finish(part("FAL_TriggerGuard", "Base", _guard, "FAL_Steel"), mm(0.3))
    finish(part("FAL_Trigger", "Base", _trigger, "FAL_Steel", origin=(0.0,) + P(712, 229)),
           mm(0.3))
    finish(part("FAL_Selector", "Base", _selector, "FAL_Steel",
                origin=(0.0,) + P(*SELECTOR)), mm(0.3))
    finish(part("FAL_MagCatch", "Base", _catch, "FAL_Steel",
                origin=(0.0,) + P(*CATCH_PIVOT)), mm(0.4))
    finish(part("FAL_BoltCarrier", "Base", _carrier, "FAL_Steel",
                origin=(0.0,) + P(962, 120)), mm(0.4))
    finish(part("FAL_CockingHandle", "Base", _cocking_handle, "FAL_Steel",
                origin=(HALF, Y(930), Z(150))), mm(0.5))
    return up
