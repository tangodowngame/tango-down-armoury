from attachments import cco
from weapon_kit import mesh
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


def _saddle(bm):
    """The clamp under the ring's foot: jaws under the rail's edges, a bolt and its knob."""
    y0, y1 = SADDLE_Y
    under = RAIL_TOP - mm(5.0)
    for side in (1, -1):
        x0, x1 = sorted((side * (RAIL_HALF + mm(0.3)), side * (RAIL_HALF + mm(3.4))))
        jaw = [(y0, under, mm(1.0)), (y1, under, mm(1.0)), (y1, SADDLE_TOP, mm(1.0)),
               (y0, SADDLE_TOP, mm(1.0))]
        mesh.slab(bm, jaw, x0, x1, mm(0.8), steps=1, segs=1)
    mesh.box(bm, (-RAIL_HALF - mm(1.5), y0 + mm(0.6), RAIL_TOP + mm(0.2)),
             (RAIL_HALF + mm(1.5), y1 - mm(0.6), SADDLE_TOP - mm(0.05)))
    y, z = (y0 + y1) / 2, RAIL_TOP - mm(1.2)
    mesh.lathe(bm, [(0, 0), (0, mm(5.6)), (mm(4.6), mm(5.6)), (mm(5.4), mm(4.8)), (mm(5.4), 0)],
               (-RAIL_HALF - mm(3.2), y, z), (-1, 0, 0), 12)
    mesh.lathe(bm, [(0, 0), (0, mm(3.6)), (mm(1.6), mm(3.6)), (mm(2.2), mm(3.0)), (mm(2.2), 0)],
               (RAIL_HALF + mm(3.2), y, z), (1, 0, 0), 12)


def _mount(bm):
    dot_sight.bridge(bm)
    _rail(bm)
    _saddle(bm)
    dot_sight.clamp_screw(bm)


def build():
    mount = part("MP5_M68Mount", COLLECTION, _mount, "MP5_Steel", origin=dot_sight.MOUNT_ORIGIN)
    finish(mount, mm(0.4), segments=1, angle=60)
    lever = part("MP5_M68Lever", COLLECTION, dot_sight.lever, "MP5_Steel",
                 origin=dot_sight.LEVER_PIVOT, parent=mount)
    finish(lever, mm(0.3), segments=1, angle=60)
    cco.place(COLLECTION, "MP5", (0.0, FRONT_Y, AXIS_Z), parent=mount)
