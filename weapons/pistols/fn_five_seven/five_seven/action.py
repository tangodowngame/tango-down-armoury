"""Trigger, slide stop, takedown lever, magazine catch and pins."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, fuse
from weapon_kit.pistol.relief import spline

from . import frame, shading
from .frame import FRAME_HALF, RELIEF, P, Y, Z, made, mm, outline
from .receiver import PIN_SINK

F = FRAME_HALF
# the blade, down its back and up its front
TRIGGER = [(208, 118)] + spline(((211.4, 122.4), (215.4, 128.6), (218.6, 136), (222, 144), (226.6, 152.4), (232.2, 160.4), (238.6, 166.6), (244.8, 169.8)), 1) + \
    spline(((246.6, 168.2), (245.4, 164.8), (241.4, 158.6), (236.6, 150), (232.8, 140), (230.2, 130), (229.2, 121)), 1) + [(228.8, 108), (222, 101), (212, 101)]
TRIGGER_HALF = 3.9

STOP_STEM = ((127.2, 77.6, 1), (149.8, 77.6, 1), (149.8, 98.2, 1), (127.2, 98.2, 1))
STOP_BAR = ((113.6, 89.6, 1.4), (153.6, 88.4, 1.4), (153.6, 96, 1.4), (113.6, 97.6, 1.4))
TAKEDOWN_PLATE = ((312.6, 78.6, 0.5), (337.2, 78.6, 0.4), (337.2, 91.2, 0.4), (312.6, 91.2, 0.5))
TAKEDOWN_PAD = ((315.4, 91.2, 1.0), (319, 76.8, 1.0), (334.4, 76.8, 1.0), (331, 91.2, 1.0))
CATCH = ((156.8, 168, 0.6), (187.4, 169, 0.6), (187.4, 183.8, 1.6), (156.8, 183, 0.6))


def _trigger(bm):
    RELIEF.both(bm, [RELIEF.edge([(c, r, TRIGGER_HALF, 0.5 if r > 160 else 1.0, 0.6 if r > 160 else 1.5) for c, r in TRIGGER], 3)])


def _slab(points, x0, x1, r, side=1, steps=2):
    return lambda bm: controls.side_slab(bm, outline(points), side, mm(x0), mm(x1), mm(r), steps=steps, segs=3)


def _ribs(line, x, count, height, half, deep):
    """Grooves up a pad's face, from the foot (col, row) to (col, row) of each end groove."""
    (c0, r0), (c1, r1) = line

    def build(bm):
        for k in range(count):
            c = c0 + (c1 - c0) * k / (count - 1)
            r = r0 + (r1 - r0) * k / (count - 1)
            lean = height * 0.26
            rings = []
            for dc, dr in ((0, 0), (lean, -height)):
                y, z = P(c + dc, r + dr)
                rings.append([(mm(x + 0.4), y - mm(half), z), (mm(x + 0.4), y + mm(half), z), (mm(x - deep), y + mm(half * 0.4), z), (mm(x - deep), y - mm(half * 0.4), z)])
            mesh.loft(bm, rings)
    return build


def _tooth(bm):
    """The bar that joins the catch's two ends and holds the magazine by its notch."""
    mesh.box(bm, (-mm(11.4), Y(185), Z(181.6)), (mm(11.4), Y(164), Z(170.6)))


def stud(bm, side, at, x0, x1, r, segs):
    """A pin's domed end, standing from x0 out to x1."""
    mesh.lathe(bm, [(0.0, mm(r)), (mm(x1 - x0 - r * 0.38), mm(r)), (mm(x1 - x0 - r * 0.12), mm(r * 0.72)), (mm(x1 - x0), 0.0)], (side * mm(x0), *at), (side, 0, 0), segs)


def _pins(bm):
    for at in (frame.TRIGGER_PIN, frame.FRONT_PIN, *frame.REAR_PINS):
        for s in (1, -1):
            stud(bm, s, at, F - PIN_SINK - 0.4, F - 0.05, 2.1, 14)
    for s in (1, -1):
        stud(bm, s, frame.MIDDLE_PIN, F - PIN_SINK - 0.4, F - 0.2, 1.4, 12)


def build():
    made("Trigger", _trigger, shading.FRAME, 0.2, (0.0, *frame.TRIGGER_PIN), angle=TURNED, segments=1)
    stop = made("SlideStop", fuse(_slab(STOP_STEM, 12.2, 14.8, 0.3, steps=1), _slab(STOP_BAR, 14.0, 19.0, 0.9)), shading.STEEL, 0.2, (0.0, *frame.STOP_PIN),
                angle=TURNED, segments=1)
    fine_cut(stop, _ribs(((118, 101), (146.6, 100)), 19.0, 8, 16, 0.5, 0.45))
    lever = made("TakedownLever", fuse(_slab(TAKEDOWN_PLATE, 12.2, 15.0, 0.3, steps=1), _slab(TAKEDOWN_PAD, 14.4, 17.9, 0.7)), shading.STEEL, 0.2,
                 (0.0, *P(325, 85)), angle=TURNED, segments=1)
    fine_cut(lever, _ribs(((318, 93), (329.6, 93)), 17.9, 5, 18, 0.42, 0.45))
    catch = made("MagazineCatch", fuse(_slab(CATCH, 10.8, 16.4, 0.6), _slab(CATCH, 10.8, 12.6, 0.4, -1, 1), _tooth), shading.FRAME, 0.2,
                 (0.0, *frame.CATCH_AT), angle=TURNED, segments=1)
    fine_cut(catch, _ribs(((158.6, 186), (180, 186)), 16.4, 8, 20, 0.5, 0.5))
    made("Pins", _pins, shading.STEEL, 0.2, angle=TURNED, segments=1)
