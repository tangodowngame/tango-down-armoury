import math

from .. import mesh
from ..mesh import mm_ as mm

PIN_R = mm(2.4)


def body(bm, stations, half, floor_r, roof_r, corner=3):
    """A receiver lofted along the gun: `stations` are (y, floor z, roof z) from the rear."""
    mesh.loft(bm, [mesh.rounded_rect(y, half, z0, z1, floor_r, roof_r, corner)
                   for y, z0, z1 in stations])


def stadium(at, c0, c1, r0, r1, r, steps=8):
    """A slot with rounded ends of radius r between columns c0 and c1 and rows r0 and r1 of the
    picture `at` maps."""
    pts = []
    cz = (r0 + r1) / 2
    for c, start in ((c0 + r, 0.5), (c1 - r, -0.5)):
        for i in range(steps + 1):
            a = math.pi * (start + i / steps)
            pts.append(at(c + r * math.cos(a), cz - r * math.sin(a)))
    return pts


def pins(bm, at, half, r=PIN_R, segs=12, proud=mm(1.2), seat=mm(3.0)):
    """The heads, both sides, of the pins that hold the trigger group."""
    for y, z in at:
        for side in (-1, 1):
            mesh.lathe(bm, [(0.0, r), (seat, r), (seat + proud / 2, r * 0.8),
                            (seat + proud, r * 0.35), (seat + proud, 0.0)],
                       (side * (half - seat), y, z), (side, 0, 0), segs)


def loading_port(bm, y0, y1, floor_z, half, depth):
    mesh.box(bm, (-half, y0, floor_z - mm(1.0)), (half, y1, floor_z + depth))


def hollow(bm, y0, y1, z0, z1, half, roof_r):
    """The room inside a receiver for the bolt, the bars and the lifter."""
    mesh.loft(bm, [mesh.rounded_rect(y, half, z0, z1, mm(1.0), roof_r) for y in (y0, y1)])


def lifter(bm, y_front, y_rear, z, half, fork=mm(16), dish=mm(1.6), thick=mm(2.0), steps=6):
    """The shell lifter: a plate dished along its length to take a shell, forked at the front."""
    def section(y, lift):
        pts = []
        for i in range(steps + 1):
            t = -1 + 2 * i / steps
            pts.append((half * t, y, z + lift + dish * t * t))
        return pts + [(x, y, pz + thick) for x, y, pz in reversed(pts)]
    mesh.loft(bm, [section(y_front, mm(1.4)), section(y_front + fork, 0.0),
                   section((y_front + y_rear) / 2, -mm(0.6)), section(y_rear, 0.0)])


def lifter_fork(bm, y_front, z, half, fork=mm(16)):
    """Cutter for the lifter's fork."""
    y0, y1 = y_front - mm(5), y_front + fork
    slot = [(-half, y0, 0.0), (half, y0, 0.0), (half, y1, half * 0.95), (-half, y1, half * 0.95)]
    loop = mesh.fillet(slot, 0.0, 4)
    mesh.loft(bm, [[(x, y, h) for x, y in loop] for h in (z - mm(12), z + mm(12))])


def bolt(bm, y_front, y_rear, z0, z1, half, roof_r, handle, reach, knob=mm(4.1), stem=mm(3.0)):
    """The bolt in its carrier, its face to the front, with the handle's (y, z) on the right: a
    stem out through the port to `reach`, and a rounded knob on it."""
    n = mm(1.5)
    rings = [mesh.rounded_rect(y_front, half - n, z0 + n, z1 - n, mm(1.0), roof_r - mm(0.5))]
    rings += [mesh.rounded_rect(y, half, z0, z1, mm(1.5), roof_r) for y in (y_front + n, y_rear)]
    mesh.loft(bm, rings)
    y, z = handle
    x = half - mm(4)
    out = reach - x
    mesh.lathe(bm, [(0.0, 0.0), (0.0, stem), (out * 0.42, stem), (out * 0.55, knob * 0.86),
                    (out * 0.8, knob), (out - mm(1.0), knob * 0.9), (out, knob * 0.6), (out, 0.0)],
               (-x, y, z), (-1, 0, 0), 16)


def trigger(bm, line, widths, half, r=0.0):
    """A curved blade: `line` runs from the pivot to the tip, `widths` its depth at each point."""
    mesh.slab(bm, mesh.strip(line, list(widths)), -half, half, r)
