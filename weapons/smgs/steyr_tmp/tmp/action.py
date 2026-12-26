"""What moves, and the sights: bolt, cocking handle, trigger, cross-bolt selector, magazine catch, bolt catch and
takedown latch."""
import bmesh

from weapon_kit import mesh, slivers
from weapon_kit.pistol import fine_cut, fuse
from weapon_kit.shapes import across, crease

from . import body, frame, shading
from .frame import BORE_Z, HALF, P, Y, Z, box, made, mm, pts, px, through

BOLT_HALF = mm(13.2)
BOLT_COLS, BOLT_STEP = (704.8, 955.0), 858.0

HANDLE = ((1057.6, 70.4, 0.4), (1065, 64.2, 1.6), (1118.8, 64.2, 1.6), (1118.8, 110.4, 1.4), (1057.6, 110.4, 1.4))
HANDLE_HALF = mm(13.0)
HANDLE_RIBS = tuple(1074.5 + 5.0 * k for k in range(8))
STEM = (871, 1064, 88.0, 95.6)

TRIGGER_FRONT = ((578, 276), (585.5, 285.5), (593.2, 297), (599.4, 311), (602.0, 325), (600.8, 338.6), (595.4, 350.6), (584.8, 361.4), (573.6, 368.6), (569.8, 371.0))
TRIGGER_BACK = ((571.4, 374.8), (576.8, 374.2), (590.4, 369.4), (603.4, 361.0), (611.4, 349.0), (615.6, 335.0), (616.4, 318), (616.2, 303), (618.4, 292), (623.4, 283), (625, 276))
TRIGGER_HALF = mm(3.9)

BUTTON_COLS, BUTTON_ROWS = (673.4, 710.2), (267.8, 295.2)
BUTTON_OUT = mm(17.6)

LEAF = ((967.2, 81, 0), (967.2, 63.0, 0.4), (978.2, 63.0, 0.4), (978.2, 81, 0))
SCREW = P(974.0, 76.4)
POST = P(310.0, 74.0)


def _bolt(bm):
    """Higher in front, where it fills the port, than at the rear, where it runs under the cocking handle."""
    a, b = BOLT_COLS
    foot, e = Z(207.0), mm(0.6)

    def ring(y, top, r, k=0.0):
        return mesh.rounded_rect(y, BOLT_HALF - k, foot + k, Z(top) - k, mm(0.8), mm(r), 5)
    mesh.loft(bm, [ring(Y(a), 118.4, 7.6, e), ring(Y(a) + e, 118.4, 7.6), ring(Y(BOLT_STEP), 118.4, 7.6), ring(Y(BOLT_STEP) + mm(0.01), 141.6, 2.8), ring(Y(b) - e, 141.6, 2.8), ring(Y(b), 141.6, 2.8, e)])


def _bolt_cuts(bm):
    mesh.cylinder(bm, (0, Y(690), BORE_Z), (0, Y(BOLT_COLS[0]) + mm(3.2), BORE_Z), mm(5.2), 20)
    # the extractor's pocket, on the right
    across(bm, P(826, 172.6), mm(1.7), -mm(11.4), -mm(20), 12)


def _handle(bm):
    mesh.slab(bm, pts(HANDLE), -HANDLE_HALF, HANDLE_HALF, mm(1.9), steps=2)


def _stem(bm):
    box(bm, *STEM, -mm(3.7), mm(3.7))


def _handle_cuts(bm):
    """The dip along its top, which the sights look through."""
    z = Z(64.2)
    mesh.extrude_y(bm, [(-mm(6.6), z + mm(1)), (-mm(5.0), z), (-mm(3.2), z - mm(2.6)), (mm(3.2), z - mm(2.6)), (mm(5.0), z), (mm(6.6), z + mm(1))], Y(1040), Y(1130))


def _handle_ribs(bm):
    for col in HANDLE_RIBS:
        for s in (1, -1):
            box(bm, col, col + 2.4, 60, 104.0, s * (HANDLE_HALF - mm(0.6)), s * (HANDLE_HALF + mm(3)))


def _trigger(bm):
    line = through(TRIGGER_FRONT, 0.10) + through(TRIGGER_BACK, 0.10) + [P(625, 264), P(578, 264)]
    mesh.slab(bm, line, -TRIGGER_HALF, TRIGGER_HALF, mm(0.7), steps=1)


def _button(s):
    c0, c1, r0, r1 = *BUTTON_COLS, *BUTTON_ROWS
    return lambda bm: mesh.slab(bm, pts(((c0, r1, 0.8), (c1, r1, 0.8), (c1, r0, 0.8), (c0, r0, 0.8))), *sorted((s * mm(13.0), s * BUTTON_OUT)), mm(0.5), steps=1, segs=2)


def _button_bar(bm):
    box(bm, 676.4, 707.4, 271.4, 291.6, -mm(14.4), mm(14.4))


def _catch(bm):
    """The right-hand end, shaped like an L."""
    line = mesh.offset(mesh.fillet(pts(body.CATCH_L), 0.0, segs=3), px(1.2))
    mesh.slab(bm, line, -mm(15.6), -mm(13.4), mm(0.35), steps=1)
    # its front leg is bent back to follow the grip's rounded corner
    y0, y1 = Y(691.0), Y(678.8)
    bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=(0, y0, 0), plane_no=(0, 1, 0))
    for v in bm.verts:
        if v.co.x < -mm(14.0) and v.co.y < y0:
            v.co.x += mm(1.5) * (v.co.y - y0) / (y1 - y0)


def _catch_button(bm):
    (c0, r0), (c1, r1) = body.CATCH_OVAL
    oval = ((c0 + 1.3, r0 + 1.3), (c1 - 1.3, r1 - 1.3))
    rings = [body.oval(oval, x, 0, segs=4, grow=-k)[0] for x, k in ((mm(13.5), 0.0), (mm(15.9), 0.0), (mm(16.3), mm(0.4)))]
    mesh.loft(bm, rings)


def _catch_bar(bm):
    box(bm, 685.4, 695.0, 359.4, 371.6, -mm(13.9), mm(14.0))


def _bolt_catch(bm):
    c0, c1 = 765.0, 799.2
    mesh.slab(bm, pts(((c0, 223.6, 0.9), (c1, 223.6, 0.9), (c1, 177.0, 0), (c0, 177.0, 0))), mm(14.4), HALF - mm(0.3), mm(0.4), steps=1, segs=2)


def _finger_pad(bm):
    """Its ends slope."""
    y0, y1 = Y(766.6), Y(797.6)
    mesh.loft(bm, [[(x, y0, Z(r1)), (x, y1, Z(r1)), (x, y1, Z(r0)), (x, y0, Z(r0))] for x, r0, r1 in ((HALF - mm(1.5), 178.4, 221.0), (HALF - mm(0.3), 178.4, 221.0), (HALF + mm(1.5), 183.0, 211.0))])


def _latch(bm):
    c0, c1, r0, r1 = body.LATCH_SLOT
    for s in (1, -1):
        box(bm, c0 + 2.2, c1 - 2.2, r0 + 1.2, 250.0, s * mm(9.4), s * mm(14.9))
    box(bm, c0 + 2.2, c1 - 2.2, 239.0, 250.0, -mm(10), mm(10))


def _pins(bm):
    for (at, *radii) in frame.PINS:
        for s, r in ((s, r) for s, r in zip((1, -1), radii) if r):
            across(bm, at, mm(r), s * (HALF - body.PIN_WAY - mm(0.6)), s * (HALF - mm(0.15)), 20, mm(0.25))


def _leaf(bm):
    mesh.slab(bm, pts(LEAF), -mm(6.6), mm(6.6), mm(0.3), steps=1, segs=2)


def _leaf_cut(bm):
    box(bm, 960, 985, 50, 70.4, -mm(1.45), mm(1.45))


def _screw(bm):
    for s in (1, -1):
        across(bm, SCREW, mm(2.3), s * mm(8.4), s * (body.SIGHT_HALF + mm(1.6)), 16, mm(0.4))


def _screw_slots(bm):
    y, z = SCREW
    for s in (1, -1):
        mesh.box(bm, (min(s * mm(10.65), s * mm(13)), y - mm(0.45), z - mm(4)), (max(s * mm(10.65), s * mm(13)), y + mm(0.45), z + mm(4)))


def _post(bm):
    y, z = POST
    mesh.lathe(bm, [(-mm(2.0), mm(1.9)), (mm(0.5), mm(1.9)), (mm(0.7), mm(1.25)), (mm(2.5), mm(1.25)), (mm(2.7), mm(1.05))], (0, y, z), (0, 0, 1), 14)


def build():
    at = (0.0, Y(BOLT_COLS[0]), BORE_Z)
    made("Bolt", _bolt, shading.BOLT, 0.2, at, segments=1, angle=60, cut=_bolt_cuts)
    handle = made("CockingHandle", fuse(_handle, _stem), shading.HANDLE, 0.3, (0.0, *P(1088, 88)), segments=1, cut=_handle_cuts)
    fine_cut(handle, _handle_ribs)
    crease(made("Trigger", _trigger, shading.CONTROL, 0.2, (0.0, *frame.TRIGGER), 179, segments=1), 40)
    made("Selector", fuse(_button(1), _button(-1), _button_bar), shading.PLASTIC, 0.2, (0.0, *frame.SELECTOR), segments=1)
    slivers.clear(made("MagCatch", fuse(_catch, _catch_button, _catch_bar), shading.PLASTIC, 0.2, (0.0, *frame.CATCH), segments=1), mm(0.05))
    slivers.clear(made("BoltCatch", fuse(_bolt_catch, _finger_pad), shading.BRIGHT, 0.2, (HALF, *P(782, 200)), segments=1))
    made("TakedownLatch", _latch, shading.BRIGHT, 0.3, (0.0, *P(361, 232)), segments=1)
    crease(made("Pins", _pins, shading.PIN, 0.2, segments=1, angle=179), 35)
    made("RearSight", _leaf, shading.SIGHT, 0.15, (0.0, *P(972.7, 72)), segments=1, cut=_leaf_cut)
    slivers.clear(made("SightScrew", _screw, shading.SIGHT, 0.15, (0.0, *SCREW), segments=1, angle=60, cut=_screw_slots))
    crease(made("FrontSight", _post, shading.SIGHT, 0.15, (0.0, *POST), segments=1, angle=179), 35)
