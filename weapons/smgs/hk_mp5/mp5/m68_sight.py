from attachments import cco
from weapon_kit import mesh, rail
from weapon_kit.scene import finish, part

from . import dot_sight, sights
from .frame import Y, mm

COLLECTION = "Sight_M68"
RAIL = (283, 361)
RAIL_TOP = dot_sight.BRIDGE_TOP + mm(5.2)
RAIL_HALF, RAIL_NECK = mm(10.6), mm(7.8)
SLOT_PITCH, SLOT = mm(10.0), mm(5.2)
SADDLE_TOP = RAIL_TOP + mm(2.6)
AXIS_Z = SADDLE_TOP + cco.FOOT
RING_COL = 337
FRONT_Y = Y(RING_COL) - sum(cco.FOOT_Y) / 2
SADDLE_Y = tuple(FRONT_Y + y for y in cco.FOOT_Y)

LENS_R = mm(13.8)
assert AXIS_Z - LENS_R > sights.DRUM_AXIS[2] + sights.DRUM_TOP + mm(1.5)
assert FRONT_Y + cco.LENGTH < sights.DRUM_AXIS[1] - sights.DRUM_R - mm(4)


def _rail(bm):
    y0, y1 = Y(RAIL[0]), Y(RAIL[1])
    base, top = dot_sight.BRIDGE_TOP - mm(0.6), RAIL_TOP
    floor = top - mm(3.0)
    mesh.extrude_y(bm, [(-RAIL_NECK, base), (RAIL_NECK, base), (RAIL_NECK, floor - mm(1.4)),
                        (RAIL_HALF, floor - mm(0.2)), (RAIL_HALF, floor + mm(0.4)),
                        (-RAIL_HALF, floor + mm(0.4)), (-RAIL_HALF, floor - mm(0.2)),
                        (-RAIL_NECK, floor - mm(1.4))], y0, y1)
    n = int((y1 - y0 + SLOT) / SLOT_PITCH)
    for i in range(n):
        a = y0 + mm(0.6) + SLOT_PITCH * i
        b = min(a + SLOT_PITCH - SLOT, y1 - mm(0.6))
        if b - a < mm(2):
            continue
        mesh.extrude_y(bm, [(-RAIL_HALF, floor + mm(0.4)), (RAIL_HALF, floor + mm(0.4)),
                            (RAIL_HALF, floor + mm(0.8)), (mm(8.4), top), (-mm(8.4), top),
                            (-RAIL_HALF, floor + mm(0.8))], a, b)


def _mount(bm):
    dot_sight.bridge(bm)
    _rail(bm)
    rail.saddle(bm, *SADDLE_Y, RAIL_TOP, SADDLE_TOP, RAIL_HALF)
    dot_sight.clamp_screw(bm)


def build():
    mount = part("MP5_M68Mount", COLLECTION, _mount, "MP5_Steel", origin=dot_sight.MOUNT_ORIGIN)
    finish(mount, mm(0.4), segments=1, angle=60)
    lever = part("MP5_M68Lever", COLLECTION, dot_sight.lever, "MP5_Steel",
                 origin=dot_sight.LEVER_PIVOT, parent=mount)
    finish(lever, mm(0.3), segments=1, angle=60)
    cco.place(COLLECTION, "MP5", (0.0, FRONT_Y, AXIS_Z), parent=mount)
