import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, mm
from .shading import name

BORE_R = mm(9.25)
SEGS = 32


def _barrel(bm):
    y0 = Y(1300)
    taper = y0 - frame.BARREL_TAPER_END_Y
    length = y0 - frame.MUZZLE_Y
    rb, rm = frame.BARREL_R_BREECH, frame.BARREL_R_MUZZLE
    profile = [(0.0, BORE_R), (0.0, rb), (taper * 0.25, rb), (taper, rm),
               (length - mm(0.5), rm), (length, rm - mm(0.5)), (length, BORE_R)]
    mesh.lathe(bm, profile, (0.0, y0, frame.BORE_Z), (0, -1, 0), SEGS, closed=True)
    _bead(bm)


def _bead(bm):
    y, z = frame.BEAD
    top = frame.BORE_Z + frame.BARREL_R_MUZZLE
    base = top - mm(0.8)
    mesh.lathe(bm, [(0.0, 0.0), (0.0, mm(1.6)), (z - base - frame.BEAD_R, mm(1.2)),
                    (z - base, frame.BEAD_R), (z - base + frame.BEAD_R * 0.8, mm(0.9)),
                    (z - base + frame.BEAD_R, 0.0)],
               (0.0, y, base), (0, 0, 1), 12)


def _tube(bm):
    z = frame.TUBE_Z
    r = frame.TUBE_R
    c0, c1 = frame.COUPLING
    mesh.cylinder(bm, (0, Y(1310), z), (0, Y(c0 + 12), z), r, SEGS)
    start = Y(c1 - 4)
    t_cap, t_end = start - Y(2404), start - frame.TUBE_FRONT_Y
    span = t_end - t_cap
    mesh.lathe(bm, [(0.0, r), (t_cap, r), (t_cap + span * 0.45, r * 0.97),
                    (t_cap + span * 0.8, r * 0.86), (t_cap + span * 0.96, r * 0.55),
                    (t_end, 0.0)],
               (0.0, start, z), (0, -1, 0), SEGS)
    cr = frame.COUPLING_R
    length = Y(c0) - Y(c1)
    mesh.lathe(bm, [(0.0, r + mm(0.5)), (mm(2.0), cr), (length - mm(2.0), cr),
                    (length, cr - mm(1.5)), (length, r - mm(0.5))],
               (0.0, Y(c0), z), (0, -1, 0), SEGS)


def _lug(bm):
    c0, c1 = frame.LUG
    z = frame.TUBE_Z
    mesh.cylinder(bm, (0, Y(c0), z), (0, Y(c1), z), frame.TUBE_R + mm(2.5), SEGS)
    half = mm(6.0)
    mesh.box(bm, (-half, Y(c1) + mm(1.5), z), (half, Y(c0) - mm(1.5), frame.BORE_Z))


def _clamp(bm):
    c0, c1 = frame.CLAMP
    y0, y1 = Y(c1), Y(c0)
    wall = mm(3.2)
    mesh.cylinder(bm, (0, y1, frame.BORE_Z), (0, y0, frame.BORE_Z),
                  frame.BARREL_R_MUZZLE + wall, SEGS)
    mesh.cylinder(bm, (0, y1, frame.TUBE_Z), (0, y0, frame.TUBE_Z), frame.TUBE_R + wall, SEGS)
    half = mm(7.5)
    mesh.box(bm, (-half, y0 + mm(1.5), frame.TUBE_Z), (half, y1 - mm(1.5), frame.BORE_Z))
    yc, zc = P(2277, 88)
    mesh.cylinder(bm, (-half - mm(3.5), yc, zc), (0.0, yc, zc), mm(5.0), 16)
    sy, sz = frame.SWIVEL
    stud_top = frame.TUBE_Z - frame.TUBE_R
    mesh.cylinder(bm, (0, sy, stud_top), (0, sy, sz + mm(4.0)), mm(3.0), 12)


def _swivel(bm):
    sy, sz = frame.SWIVEL
    r = mm(4.6)
    pts = [(0.0, sy + r * math.cos(2 * math.pi * i / 16), sz - r * math.sin(2 * math.pi * i / 16))
           for i in range(17)]
    mesh.sweep(bm, pts, mm(1.2), 8)


def build():
    steel = name("Steel")
    barrel = finish(part("R870_Barrel", "Base", _barrel, steel), mm(0.2))
    tube = finish(part("R870_Tube", "Base", _tube, steel), mm(0.4))
    lug = finish(part("R870_Lug", "Base", _lug, steel), mm(0.4))
    clamp = finish(part("R870_Clamp", "Base", _clamp, steel), mm(0.6))
    swivel = part("R870_Swivel", "Base", _swivel, steel)
    return barrel, tube, lug, clamp, swivel
