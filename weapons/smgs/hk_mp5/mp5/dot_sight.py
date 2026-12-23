from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, receiver, sights
from .frame import Y, mm

TOP = frame.TUBE_Z + receiver.ARC_R
BRIDGE = (270, 362)
BRIDGE_BOTTOM = TOP + mm(1.2)
BRIDGE_TOP = BRIDGE_BOTTOM + mm(5)
SKIRT = (mm(13.5), mm(16))
SKIRT_LOW = frame.TUBE_Z + mm(4)
RINGS = (290, 342)
RING_WIDTH = mm(12)
RING_WALL = mm(3)
PEDESTAL = mm(15)
TUBE_R = mm(15)
DOT_Z = BRIDGE_TOP + PEDESTAL + RING_WALL + TUBE_R
SIGHT_FRONT, SIGHT_LENGTH = Y(258), mm(118)
HOOD_R = mm(19)
MOUNT_ORIGIN = (0.0, Y(316), TOP)
LEVER_PIVOT = (SKIRT[1] + mm(1.0), Y(receiver.RECESS_COLS[0]), frame.TUBE_Z + mm(11.5))

assert DOT_Z > sights.SIGHT_LINE_Z
assert DOT_Z - (HOOD_R - mm(3.4)) > sights.DRUM_AXIS[2] + sights.DRUM_TOP + mm(2)


def _claw(bm, col, side):
    (x, z), (nx, nz) = receiver.recess(col, side)
    c = receiver.RECESS_R - receiver.RECESS_DEPTH
    hx, hz = x + nx * (c + mm(0.3)), z + nz * (c + mm(0.3)) - mm(0.1)
    y = Y(col)
    half = receiver.RECESS_LENGTH / 2 - mm(0.5)
    inner = max(abs(hx) + mm(0.9), receiver.ARC_R + mm(0.4))
    x0, x1 = sorted((side * inner, side * (SKIRT[0] + mm(1.2))))
    leg = mesh.fillet([(y - mm(4), hz - mm(1.8)), (y + mm(4), hz - mm(1.8)),
                       (y + mm(4), SKIRT_LOW + mm(3)), (y - mm(4), SKIRT_LOW + mm(3))], mm(1.2),
                      segs=1)
    mesh.slab(bm, leg, x0, x1, mm(0.6), steps=1, segs=1)
    mesh.lathe(bm, [(0, 0), (0, mm(1.5)), (2 * half, mm(1.5)), (2 * half, 0)],
               (hx, y - half, hz), (0, 1, 0), 4, phase=0.785)


def bridge(bm):
    y0, y1 = Y(BRIDGE[0]), Y(BRIDGE[1])
    si, so = SKIRT
    sec = [(-so, SKIRT_LOW, mm(1)), (-si, SKIRT_LOW, mm(1)), (-si, BRIDGE_BOTTOM, mm(1.5)),
           (si, BRIDGE_BOTTOM, mm(1.5)), (si, SKIRT_LOW, mm(1)), (so, SKIRT_LOW, mm(1)),
           (so, BRIDGE_TOP, mm(2)), (-so, BRIDGE_TOP, mm(2))]
    with mesh.transformed(bm, mesh.SWAP_XY):
        mesh.slab(bm, sec, y0, y1, mm(1.2), steps=1, segs=1)
    for col in receiver.RECESS_COLS:
        for side in (1, -1):
            _claw(bm, col, side)


def _rings(bm):
    for col in RINGS:
        y = Y(col)
        w = RING_WIDTH / 2
        p = w - mm(1.2)
        ped = [(y - p, BRIDGE_TOP - mm(0.6)), (y + p, BRIDGE_TOP - mm(0.6)),
               (y + p, DOT_Z - TUBE_R - mm(1)), (y - p, DOT_Z - TUBE_R - mm(1))]
        mesh.slab(bm, ped, -mm(9), mm(9), mm(1), steps=1, segs=1)
        r_in, r_out = TUBE_R - mm(0.1), TUBE_R + RING_WALL
        mesh.lathe(bm, [(0, r_in), (0, r_out - mm(0.6)), (mm(0.6), r_out),
                        (RING_WIDTH - mm(0.6), r_out), (RING_WIDTH, r_out - mm(0.6)),
                        (RING_WIDTH, r_in)], (0, y - w, DOT_Z), (0, 1, 0), 16, closed=True)


def clamp_screw(bm):
    y = Y(receiver.RECESS_COLS[0])
    mesh.lathe(bm, [(0, 0), (0, mm(5.2)), (mm(2.6), mm(5.2)), (mm(3.4), mm(4.4)), (mm(3.4), 0)],
               (-SKIRT[1] - mm(0.5), y, frame.TUBE_Z + mm(10)), (-1, 0, 0), 6, phase=0.5)


def _mount(bm):
    bridge(bm)
    _rings(bm)
    clamp_screw(bm)


SWAP_XZ = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))


def lever(bm):
    x, y, z = LEVER_PIVOT
    mesh.lathe(bm, [(0, 0), (0, mm(4.2)), (mm(3.8), mm(4.2)), (mm(4.4), mm(3.6)), (mm(4.4), 0)],
               (x - mm(1.4), y, z), (1, 0, 0), 10)
    yr = y + mm(42)
    plan = [(y - mm(3), x - mm(0.4), mm(2)), (yr, x - mm(0.4), mm(1)), (yr, x + mm(4), mm(1.5)),
            (yr - mm(14), x + mm(1.8), mm(3)), (y - mm(3), x + mm(1.8), mm(1.5))]
    with mesh.transformed(bm, SWAP_XZ):
        mesh.slab(bm, plan, z - mm(3), z + mm(3), mm(0.7), steps=1, segs=1)


def _sight(bm):
    y, z = SIGHT_FRONT, DOT_Z
    L, h, t = SIGHT_LENGTH, HOOD_R, TUBE_R
    inner = h - mm(3.4)
    prof = [(mm(10), 0), (mm(10), inner), (mm(0.6), inner), (0, inner + mm(0.6)),
            (0, h - mm(0.6)), (mm(0.6), h), (mm(17), h), (mm(21), t), (mm(46), t),
            (mm(48), t + mm(1.8)), (mm(72), t + mm(1.8)), (mm(74), t), (mm(96), t),
            (mm(100), h), (L - mm(0.6), h), (L, h - mm(0.6)), (L, inner + mm(0.6)),
            (L - mm(0.6), inner), (L - mm(10), inner), (L - mm(10), 0)]
    before = set(bm.faces)
    mesh.lathe(bm, prof, (0, y, z), (0, 1, 0), 32)
    for f in set(bm.faces) - before:
        ys = [v.co.y for v in f.verts]
        if max(ys) - min(ys) < 1e-7 and abs(ys[0] - (y + L / 2)) > L / 2 - mm(10.5):
            f.material_index = 1
    band = t + mm(1.8)
    mid = y + mm(60)
    for d in ((0, 0, 1), (-1, 0, 0)):
        base = (d[0] * (band - mm(1)), mid, z + d[2] * (band - mm(1)))
        mesh.lathe(bm, [(0, 0), (0, mm(8)), (mm(9.2), mm(8)), (mm(9.8), mm(7.4)), (mm(9.8), 0)],
                   base, d, 12)
    bx = band + mm(2)
    mesh.lathe(bm, [(0, 0), (0, mm(6.4)), (mm(0.8), mm(7.2)), (mm(30.2), mm(7.2)),
                    (mm(31), mm(6.4)), (mm(31), 0)], (bx, y + mm(44), z - mm(1)), (0, 1, 0), 14)


def build():
    mount = part("MP5_ClawMount", "Sight_Dot", _mount, "MP5_Steel", origin=MOUNT_ORIGIN)
    finish(mount, mm(0.4), segments=1, angle=60)
    arm = part("MP5_ClawLever", "Sight_Dot", lever, "MP5_Steel", origin=LEVER_PIVOT,
               parent=mount)
    finish(arm, mm(0.3), segments=1, angle=60)
    sight = part("MP5_SightDot", "Sight_Dot", _sight, ["MP5_Anodised", "MP5_Lens"],
                 origin=(0.0, SIGHT_FRONT + SIGHT_LENGTH / 2, DOT_Z), parent=mount)
    finish(sight, mm(0.4), segments=1, angle=60)
