"""Trigger, slide stop, takedown lever, magazine catch and pins."""
import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, fuse

from . import frame, shading
from .curve import curve
from .frame import FRAME_HALF, RELIEF, P, Y, Z, made, mm, outline
from .receiver import PIN_SINK, STOP_FLOOR, TAKEDOWN_FLOOR

F = FRAME_HALF
# the blade, down its back and up its front
TRIGGER_LINE = ((211.6, 122), (215.4, 129), (218.4, 137.4), (222, 146.8), (226.6, 155), (232.2, 162.2), (238, 167.2), (242.6, 169.7), (244.9, 170.3), (246.6, 169.6),
                (247.1, 168), (246, 165.2), (242.2, 159.8), (237.8, 153), (234, 145.4), (231.2, 137), (229.7, 129), (229.1, 121))
TRIGGER = [(208, 118), *curve(TRIGGER_LINE, 0.06, 0.2), (228.8, 108), (222, 101), (212, 101)]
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
    """A pin's domed end, standing from x0 out to x1, open at the buried end."""
    rings = mesh.lathe(bm, [(0.0, mm(r)), (mm(x1 - x0 - r * 0.38), mm(r)), (mm(x1 - x0 - r * 0.12), mm(r * 0.72)), (mm(x1 - x0), 0.0)], (side * mm(x0), *at), (side, 0, 0), segs)
    bm.faces.remove(next(f for f in rings[0][0].link_faces if len(f.verts) == segs))


def _pins(bm):
    for at in (frame.TRIGGER_PIN, frame.FRONT_PIN, *frame.REAR_PINS):
        for s in (1, -1):
            stud(bm, s, at, F - PIN_SINK - 0.4, F - 0.05, 2.1, 14)
    for s in (1, -1):
        stud(bm, s, frame.MIDDLE_PIN, F - PIN_SINK - 0.4, F - 0.2, 1.4, 12)


def _open_back(ob, x):
    """Takes off what is buried in the frame, nearer the middle than x."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.x < mm(x) for v in f.verts)], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def build():
    made("Trigger", _trigger, shading.FRAME, 0.2, (0.0, *frame.TRIGGER_PIN), angle=TURNED, segments=1)
    stop = made("SlideStop", fuse(_slab(STOP_STEM, 12.2, 14.8, 0.3, steps=1), _slab(STOP_BAR, 14.0, 19.0, 0.9)), shading.STEEL, 0.2, (0.0, *frame.STOP_PIN),
                angle=TURNED, segments=1)
    fine_cut(stop, _ribs(((118, 101), (146.6, 100)), 19.0, 8, 16, 0.5, 0.45))
    _open_back(stop, STOP_FLOOR - 0.05)
    lever = made("TakedownLever", fuse(_slab(TAKEDOWN_PLATE, 12.2, 15.0, 0.3, steps=1), _slab(TAKEDOWN_PAD, 14.4, 17.9, 0.7)), shading.STEEL, 0.2,
                 (0.0, *P(325, 85)), angle=TURNED, segments=1)
    fine_cut(lever, _ribs(((318, 93), (329.6, 93)), 17.9, 5, 18, 0.42, 0.45))
    _open_back(lever, TAKEDOWN_FLOOR - 0.05)
    catch = made("MagazineCatch", fuse(_slab(CATCH, 10.8, 16.4, 0.6), _slab(CATCH, 10.8, 12.6, 0.4, -1, 1), _tooth), shading.FRAME, 0.2,
                 (0.0, *frame.CATCH_AT), angle=TURNED, segments=1)
    fine_cut(catch, _ribs(((158.6, 186), (180, 186)), 16.4, 8, 20, 0.5, 0.5))
    made("Pins", _pins, shading.STEEL, 0.2, angle=TURNED, segments=1)
