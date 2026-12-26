"""The front cap with its hooked nose, the barrel and flash hider, and the folding front grip."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.shapes import across, crease, lerp_line, turned
from weapon_kit.maker import TURNED

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts, px, through
from .receiver import SEAM

CAP_FRONT = [(106, 218.5), (112, 213), (128, 207), (150, 200), (172, 194), (200, 186.5), (215, 182.5), (234, 177.5), (257, 171), (270, 168.5), (288, 167)]
# (row, half width in mm) from the foot up, at the seam and at the front edge
CAP_SIDE = [(288, 13.5), (286.8, 15.5), (274, 19.0), (268, 19.8), (215, 19.8), (176.6, 19.8), (174.6, 19.2), (171, 19.0), (130.5, 15.6), (113.2, 15.2), (102, 14.6)]
CAP_BEND = CAP_SIDE[:-2] + [(113.6, 14.6), (104.4, 14.0)]
CAP_MOUTH = [(288, 13.0), (286.8, 14.8), (274, 17.6), (268, 18.0), (215, 18.0), (176.6, 18.0), (174.6, 17.7), (171, 17.4), (130.5, 14.4), (114, 12.9), (106.4, 12.2)]
CAP_CREASE = [(104.4, 249), (114, 236), (130.5, 213)]  # where the leaning side meets the upright one, up at the seam
CORNER = 19.0  # cols from the front edge to where the side is at its full width
HOOK = [(167.6, 279, 0), (165, 296, 0), (162, 309, 1), (164, 319, 2.0), (172, 323.4, 1.4), (180.5, 321.6, 1.6), (188, 311, 0), (201, 291, 3), (214, 284, 0), (214, 276, 0)]

HIDER = [(27.4, 5.3), (31, 6.8), (38, 7.55), (132, 7.55), (133.4, 7.1), (140.6, 6.9), (142, 7.6), (145.6, 7.6), (146.4, 5.7), (153.6, 5.7),
         (155.6, 7.5), (186, 7.5)]
HIDER_BORE = [(186, 4.7), (36, 4.7), (31, 3.6)]
VENT = [(38.5, 0), (60, 1.32), (108, 1.32), (128.5, 0)]
VENTS = 7  # one faces each side squarely and has none opposite: the picture shows no light through it

CHEEK_ARC = [(264.6, 330), (265.4, 319), (270.4, 308.6), (279.6, 300), (292, 294.6), (308, 293), (324, 294.4), (338.6, 299.6), (350, 308.4), (357, 319), (360, 333)]
CHEEK_FOOT = [(360, 586), (353, 596), (329.6, 605), (273, 621), (267.4, 614)]
CHEEKS = (mm(9.4), mm(14.5))
BUTTON_R, BUTTON_WELL = px(18.4), px(22.4)
RIDGES, RIDGE_ROWS, RIDGE_PITCH = 7, (491.6, 572), 11.5
SLIDE_COL = 329.6


def _side(profile, cols):
    left = [(mm(x), Y(cols(r)), Z(r)) for r, x in profile]
    return left + [(-x, y, z) for x, y, z in reversed(left)]


def _cap(bm):
    def lip(row):
        return lerp_line(CAP_FRONT, row)

    def seam(row):
        return lerp_line(SEAM, row) - 1.4
    full = [(r, a + (b - a) * 0.86) for (r, a), (_, b) in zip(CAP_MOUTH, CAP_SIDE)]

    def crease_at(row):
        ahead = lip(row) + CORNER
        return max(ahead + 2, lerp_line(CAP_CREASE, row)) if row <= 131 else ahead + 2
    mesh.loft(bm, [_side(CAP_MOUTH, lip), _side(full, lambda r: lip(r) + CORNER), _side(CAP_BEND, crease_at), _side(CAP_SIDE, seam)])
    # a tongue across the seam, so that no light shows through it
    rows = (108, 171, 284)
    mesh.prism(bm, [P(seam(r) - 6, r) for r in rows] + [P(seam(r) + 3.8, r) for r in reversed(rows)], -mm(12.6), mm(12.6))
    mesh.slab(bm, pts(HOOK), -mm(8.0), mm(8.0), mm(1.4), steps=1)


def _cap_cuts(bm):
    bore = [(0, mm(8.6)), (px(60), mm(8.6)), (px(60), mm(7.7)), (px(160), mm(7.7))]
    mesh.lathe(bm, bore, (0, Y(140), frame.BORE_Z), (0, 1, 0), 28)
    y, z = P(196, 173)
    mesh.cylinder(bm, (0, Y(160), z), (0, Y(214), z), mm(3.2), 16)


def _hider(bm):
    line = [(Y(c), mm(r)) for c, r in HIDER + HIDER_BORE]
    turn = Matrix.Rotation(math.radians(4.0), 4, "Y")  # so that no vent's edge runs along a facet's
    with mesh.transformed(bm, Matrix.Translation((0, 0, frame.BORE_Z)) @ turn):
        turned(bm, line, 0.0, 3 * VENTS, closed=True)


def _vents(bm):
    up = [(Y(c), mm(h)) for c, h in VENT]
    outline = up + [(y, -z) for y, z in reversed(up[1:-1])]
    for k in range(VENTS):
        with mesh.transformed(bm, Matrix.Translation((0, 0, frame.BORE_Z)) @ Matrix.Rotation(math.pi * 2 * k / VENTS, 4, "Y")):
            mesh.prism(bm, outline, mm(4.0), mm(9.0))


BARREL_FRONT = Y(118.0)


def _barrel(bm):
    y0 = BARREL_FRONT
    y1 = y0 + frame.BARREL
    turned(bm, [(y0, mm(2.35)), (y0, mm(4.55)), (y0 + mm(24), mm(4.55)), (y0 + mm(24.6), mm(6.6)), (y1, mm(6.6)), (y1, mm(3.2)), (y1 - mm(30), mm(2.35))], frame.BORE_Z, 14, closed=True)


def _extension(bm):
    """The ring behind the barrel that the bolt locks into, seen through the port."""
    turned(bm, [(Y(682), mm(3.6)), (Y(682), mm(8.6)), (Y(788), mm(8.6)), (Y(788), mm(4.4)), (Y(779), mm(3.6))], frame.BORE_Z, 14, closed=True)


def _cheek():
    return through(CHEEK_ARC, 0.12) + [P(*p) for p in CHEEK_FOOT]


def _front_grip(bm):
    x0, x1 = CHEEKS
    for s in (1, -1):
        mesh.slab(bm, _cheek(), *sorted((s * x0, s * x1)), mm(0.9), steps=1)
        with mesh.material(1):
            mesh.lathe(bm, [(-mm(2), 0), (-mm(2), px(4.6)), (mm(0.35), px(4.6)), (mm(0.6), px(3.2)), (mm(0.6), 0)], (s * x1, *P(293.5, 578)), (s, 0, 0), 12)
    core = [(268, 374, 0), (357, 374, 0), (357, 590, 0), (330, 602, 0), (275, 618, 0), (270, 612, 0)]
    mesh.slab(bm, pts(core), -mm(12.6), mm(12.6), mm(0.8), steps=1)
    spine = [(340, 374, 0), (365, 374, 1), (369, 380, 1), (369, 488, 0.8), (340, 488, 0)]
    mesh.slab(bm, pts(spine), -mm(9.0), mm(9.0), mm(1.4), steps=1)


def _front_grip_cuts(bm):
    mesh.box(bm, (-mm(3.3), Y(316), Z(400.5)), (mm(3.3), Y(380), Z(360)))
    for s in (1, -1):
        across(bm, frame.FRONT_GRIP, BUTTON_WELL, s * mm(12.7), s * mm(20), 20)
        mesh.box(bm, (min(s * mm(8), s * mm(20)), Y(SLIDE_COL), Z(640)), (max(s * mm(8), s * mm(20)), Y(380), Z(491.4)))
    mesh.box(bm, (-mm(20), Y(SLIDE_COL), Z(640)), (mm(20), Y(380), Z(491.4)))


def _button(bm):
    for s in (1, -1):
        prof = [(-mm(0.2), BUTTON_R), (mm(1.4), BUTTON_R), (mm(1.9), BUTTON_R - mm(0.5)), (mm(1.9), BUTTON_R - mm(1.3)), (mm(1.6), BUTTON_R - mm(1.7)), (mm(1.6), 0)]
        mesh.lathe(bm, prof, (s * mm(12.7), *frame.FRONT_GRIP), (s, 0, 0), 20)


def _slide(bm):
    """The ridged catch at the foot."""
    def layer(row, x, back, nose):
        c0, mid = SLIDE_COL + 0.15, 356.0 if back > 358 else back - 3
        half = [(x, c0), (x, mid), (x - mm(nose), back)]
        return [(a, Y(c), Z(row)) for a, c in half] + [(-a, Y(c), Z(row)) for a, c in reversed(half)]
    top, foot = RIDGE_ROWS
    high, low = mm(14.4), mm(13.5)
    rings = [layer(top, low, 357, 0.6)]
    for k in range(RIDGES):
        r = top + RIDGE_PITCH * k
        rings += [layer(r + 1.6, low, 358, 0.6), layer(r + 4.0, high, 368.4, 5.8), layer(r + 8.0, high, 368.4, 5.8), layer(r + 10.4, low, 358, 0.6)]
    rings += [layer(foot + 3, low, 358, 0.6), layer(foot + 4, high, 359.4, 1.0), layer(586, high, 359.4, 1.0), layer(594.6, high, 353.0, 1.0)]
    last = [(a, y, Z(594.6 + (y - Y(353)) / -px(1) * 0.39)) for a, y, _ in layer(594.6, high, 353.0, 1.0)]
    mesh.loft(bm, rings[:-1] + [last])


def build():
    polymer = shading.POLYMER
    made("FrontCap", _cap, polymer, 0.45, segments=1, angle=35, cut=_cap_cuts)
    hider = made("FlashHider", _hider, shading.HIDER, 0.2, segments=1, angle=TURNED, sharp=32, cut=_vents)
    made("Barrel", _barrel, shading.STEEL, 0.2, segments=1, angle=TURNED)
    made("BarrelExtension", _extension, shading.STEEL, 0.2, segments=1, angle=TURNED)
    for name in ("Barrel", "BarrelExtension"):
        crease(frame.found(name))
    pivot = (0.0, *frame.FRONT_GRIP)
    grip = made("FrontGrip", _front_grip, [polymer, shading.PIN_BLACK], 0.35, pivot, segments=1, cut=_front_grip_cuts)
    crease(made("FrontGripSlide", _slide, polymer, 0.2, pivot, segments=1, angle=TURNED, parent=grip))
    button = made("FrontGripButton", _button, shading.PIN_BLACK, 0.2, pivot, segments=1, angle=TURNED, parent=grip)
    crease(button)
    return hider
