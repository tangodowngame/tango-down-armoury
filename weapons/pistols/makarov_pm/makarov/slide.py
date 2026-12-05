import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm, px

REAR_TOP = [(37, 350), (45, 330), (70, 285), (100, 230), (130, 178), (140, 160),
            (160, 135), (178, 105), (192, 75), (200, 50)]
NOSE = [(1940, 50, 397, 0.0), (1958, 58, 388, 0.35), (1968, 68, 375, 0.9),
        (1974, 84, 356, 1.7), (1978, 108, 330, 2.8)]
CHAMFER = (1500, 1750)
BOTTOM_R, CHAMFER_R = mm(0.8), px(397 - 310)
ARC = 7

FRONT_SIGHT = [(1874, 52), (1884, 26), (1940, 31), (1949, 52)]
REAR_SIGHT = [(244, 64), (252, 8), (300, 6), (330, 64)]
REAR_SIGHT_HALF = mm(5.4)
NOTCH_HALF, NOTCH_DEPTH = mm(1.3), mm(1.6)

PORT = [(866, 55), (1128, 55), (1136, 118), (1128, 182), (866, 182)]
SERRATIONS = 18
SERRATION_COLS = (260, 832)
SERRATION_LEAN, SERRATION_W, SERRATION_DEPTH = 45, 12, mm(0.8)
LEFT_SERRATIONS_FROM = 520
MUZZLE_HOLE_R = mm(6.9)


def _ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def section(y, half, z_bot, z_top, r_bot, inset=0.0):
    half -= inset
    shoulder = min(frame.SLIDE_SHOULDER_Z, z_top - mm(1.0))
    rise = z_top - shoulder
    top_half = max(mm(1.0), min(frame.SLIDE_TOP_HALF, half - rise * 0.6) - inset)
    r_bot = min(r_bot, half * 0.9, (shoulder - z_bot) * 0.9)
    right = []
    for i in range(4):
        a = math.radians(-90 + 90 * i / 3)
        right.append((half - r_bot + r_bot * math.cos(a), z_bot + r_bot + r_bot * math.sin(a)))
    for i in range(ARC + 1):
        a = math.pi / 2 * i / ARC
        right.append((top_half + (half - top_half) * math.cos(a), shoulder + rise * math.sin(a)))
    left = [(-x, z) for x, z in reversed(right)]
    return [(x, y, z) for x, z in right + left]


def _top_row(col):
    for (c0, r0), (c1, r1) in zip(REAR_TOP, REAR_TOP[1:]):
        if c0 <= col <= c1:
            return r0 + (r1 - r0) * (col - c0) / (c1 - c0)
    return 50


def _stations():
    cols = [c for c, _ in REAR_TOP] + [260, 520, 860, 1140, 1300, 1450]
    cols += [CHAMFER[0] + (CHAMFER[1] - CHAMFER[0]) * k / 6 for k in range(1, 7)]
    cols += [1850]
    rings = []
    for c in sorted(set(cols)):
        k = _ease((c - CHAMFER[0]) / (CHAMFER[1] - CHAMFER[0]))
        r = BOTTOM_R + (CHAMFER_R - BOTTOM_R) * k
        rings.append(section(Y(c), frame.SLIDE_HALF, frame.SLIDE_BOTTOM_Z, Z(_top_row(c)), r))
    for c, top, bottom, inset in NOSE:
        rings.append(section(Y(c), frame.SLIDE_HALF, Z(bottom), Z(top), CHAMFER_R, mm(inset)))
    return rings


def _slide(bm):
    mesh.loft(bm, _stations())
    mesh.slab(bm, [P(c, r) for c, r in FRONT_SIGHT], -mm(1.4), mm(1.4), mm(0.3))


def _cuts(bm):
    big = frame.SLIDE_HALF + mm(2.0)
    mesh.prism(bm, mesh.fillet([P(c, r) for c, r in PORT], mm(1.5)), -big, -mm(0.6))
    lo, hi = SERRATION_COLS
    for i in range(SERRATIONS):
        c = lo + (hi - lo) * i / (SERRATIONS - 1)
        w = SERRATION_W / 2
        groove = [P(c - w, 395), P(c + w, 395), P(c + w + SERRATION_LEAN, 198),
                  P(c - w + SERRATION_LEAN, 198)]
        x = frame.SLIDE_HALF - SERRATION_DEPTH
        mesh.prism(bm, groove, -big, -x)
        if c >= LEFT_SERRATIONS_FROM:
            mesh.prism(bm, groove, x, big)
    y = frame.SLIDE_FRONT_Y
    mesh.cylinder(bm, (0, y - mm(2.0), frame.BORE_Z), (0, y + mm(14.0), frame.BORE_Z),
                  MUZZLE_HOLE_R, 24)


def _rear_sight(bm):
    mesh.slab(bm, [P(c, r) for c, r in REAR_SIGHT], -REAR_SIGHT_HALF, REAR_SIGHT_HALF,
              mm(0.4))


def _notch(bm):
    y0, y1 = Y(REAR_SIGHT[-1][0]) - mm(1.0), Y(REAR_SIGHT[0][0]) + mm(1.0)
    top = Z(6)
    mesh.box(bm, (-NOTCH_HALF, min(y0, y1), top - NOTCH_DEPTH),
             (NOTCH_HALF, max(y0, y1), top + mm(2.0)))


def build():
    origin = (0.0, frame.SLIDE_REAR_Y, frame.BORE_Z)
    s = part("MAK_Slide", "Base", _slide, "MAK_Blued", origin=origin)
    finish(s, mm(0.5), segments=2, cut=_cuts)
    rs = part("MAK_RearSight", "Base", _rear_sight, "MAK_Blued",
              origin=(0.0, Y(287), Z(64)), parent=s)
    finish(rs, mm(0.3), segments=1, cut=_notch)
    return s
