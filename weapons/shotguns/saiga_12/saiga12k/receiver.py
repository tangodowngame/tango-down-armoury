"""The stamped receiver with its taller front half, the low mount for a sight on its left, and what
shows in its openings."""
from weapon_kit import mesh
from weapon_kit.ak.cover import catch
from weapon_kit.shapes import crease, lerp_line, side_slab, stud

from . import frame, shading
from .frame import FRONT, FRONT_HALF, MAG_AT, REAR, STOCK, P, Y, Z, made, mm, pts

FLOOR = [(REAR, 165.8), (590, 161.2), (692, 156.4), (756, 152.8), (FRONT, 145.2)]
ROOF, STEP_ROOF, PORT_SILL, LEFT_SILL, TRUNNION = 91.3, 89.0, 83.6, 70.0, 48.8
BEND = (mm(1.7), mm(3.0))
SHELF, INSIDE = 98.8, 120.0
POCKET = [(821, 62, 0), (905, 62, 0), (905, 72.5, 0), (935.4, 72.5, 1.5), (935.4, 116, 1.0), (821, 116, 5)]
POCKET_DEEP = mm(1.5)
SLOT = (936.6, 69.6, 116.2)
RIVETS = ((484.5, 100), (496.5, 149), (545, 124))
FRONT_RIVETS = ((832, 124.6), (909, 126), (930, 126))
LEFT_RIVETS = ((832, 124.6), (930, 126))
TRUNNION_PIN = (925, 66.8)
PINS = ((615.5, 149.5), (689, 136))
RIVET, PIN = mm(3.1), mm(2.5)
FRONT_TAB = [(913.6, 143, 0), (913.6, 148.2, 0.4), (922, 148.2, 0.4), (922, 143, 0)]
# the mount on the left: a low plate round the pins, its lower edge stepped, with a notch for the sight's clamp
MOUNT = [(744, 111.5, 1.5), (565, 114.8, 1.5), (565, 134, 2), (616, 134, 1), (623, 141, 1.5), (630, 153.4, 1.5), (666, 152.6, 1.5), (672, 138, 4),
         (679, 126.4, 4), (692, 123.6, 5), (706, 129.4, 3), (742, 136.4, 1.5)]
MOUNT_OUT = mm(4.6)
MOUNT_NOTCH = [(661, 108, 0), (661, 138.6, 0.8), (643, 138.6, 0.8), (643, 108, 0)]
MOUNT_SLOT = [(612, 121.6, 1.2), (574, 122.4, 1.2), (574, 129, 1.2), (608, 128.4, 1.2)]
MOUNT_RIVET = (728, 122)
COVER_CATCH = (467, 65.6)
CATCH_STOP = [(474.6, 63, 0), (474.6, 53, 0.6), (481, 53, 0.6), (481, 63, 0)]


def _ring(col, wide, right, left, lean=0.0):
    """One section: half its width on the right, and the sills' rows on each side, or for a tuple a rounded shoulder up to the trunnion's top."""
    a, b = BEND
    foot = Z(lerp_line(FLOOR, col))

    def side(sill, half):
        if isinstance(sill, tuple):
            low, top, crown = Z(sill[0]), Z(sill[1]), mm(12.5)
            r = half - crown
            up = [(half, low), (half - r * 0.16, low + (top - low) * 0.52), (half - r * 0.50, low + (top - low) * 0.86), (crown, top)]
        else:
            e, top = mm(0.8), Z(sill)
            up = [(half, top - e), (half - e, top), (mm(14.0), top), (mm(12.5), top)]
        return [(half - a, foot), (half, foot + b), *up]
    pick = [(x, z) for x, z in side(left, frame.RECEIVER)] + [(-x, z) for x, z in reversed(side(right, wide))]
    y, top = Y(col), Z(STEP_ROOF)
    return [(x, y - lean * (z - foot) / (top - foot), z) for x, z in pick]


def half_at_front(s):
    return frame.RECEIVER if s > 0 else FRONT_HALF


def _receiver(bm):
    rear, front, lean = frame.RECEIVER, FRONT_HALF, mm(1.6)
    rings = [_ring(REAR, rear, ROOF, ROOF, -mm(1.2)), _ring(600, rear, ROOF, ROOF), _ring(692, rear, ROOF, ROOF), _ring(754.2, rear, ROOF, ROOF, lean),
             _ring(756.4, front, STEP_ROOF, ROOF, lean), _ring(795, front, STEP_ROOF, ROOF), _ring(803, front, PORT_SILL, ROOF),
             _ring(817, front, PORT_SILL, ROOF), _ring(831.6, front, PORT_SILL, LEFT_SILL), _ring(908.8, front, PORT_SILL, LEFT_SILL),
             _ring(909.6, front, (68.0, TRUNNION), (68.0, TRUNNION)), _ring(FRONT, front, (68.0, TRUNNION), (68.0, TRUNNION))]
    mesh.loft(bm, rings)
    # its front end inside the fore-end
    mesh.box(bm, (-mm(14.6), Y(952), Z(143.4)), (mm(14.6), Y(940), Z(56)))
    # a rib across the rear face that stands in a slot in the stock and shuts the joint to the light
    mesh.prism(bm, [P(465, 92.4), P(457.8, 92.4), P(460.0, 165.2), P(465, 165.2)], -mm(10), mm(10))
    # the lug at the back that the cover's end sits against
    mesh.slab(bm, pts([(463, 104, 0), (463, 82.6, 1.2), (468.6, 82.2, 1.2), (470.6, 104, 0)]), -mm(8), mm(8), mm(0.8), steps=1)


def _receiver_inside(bm):
    y = MAG_AT[1]
    mesh.box(bm, (-frame.CHANNEL, Y(908.3), Z(SHELF)), (frame.CHANNEL, Y(500), Z(40)))
    mesh.box(bm, (-frame.WELL, Y(904), Z(INSIDE)), (frame.WELL, Y(502), Z(SHELF - 4)))
    mesh.box(bm, (-frame.WELL, y - mm(78.6), Z(190)), (frame.WELL, y + mm(3.0), Z(INSIDE - 5)))
    mesh.box(bm, (-mm(4.4), Y(643), Z(190)), (mm(4.4), Y(609.5), Z(INSIDE - 5)))


def _receiver_cuts(bm):
    STOCK.latch_opening(bm)
    col, top, foot = SLOT
    for s in (1, -1):
        x = half_at_front(s)
        mesh.flared_cut(bm, pts(POCKET), s * (x - POCKET_DEEP), s * x, mm(1.0), steps=1, segs=4)
        x0, x1 = sorted((s * mm(15.6), s * mm(30)))
        mesh.box(bm, (x0, Y(FRONT + 4), Z(foot)), (x1, Y(col), Z(top)))


def _rivets(bm):
    rear, front = frame.RECEIVER, FRONT_HALF
    for s, x, places in ((-1, rear, RIVETS), (-1, front, FRONT_RIVETS), (1, rear, LEFT_RIVETS)):
        for at in places:
            stud(bm, s, x, P(*at), RIVET, mm(1.3), 14)
    for s in (1, -1):
        stud(bm, s, half_at_front(s), P(*TRUNNION_PIN), mm(2.0), mm(1.15), 12)
    mesh.slab(bm, pts(FRONT_TAB), -mm(5), mm(5), mm(0.4), steps=1)


def _pins(bm):
    for s, places in ((-1, PINS), (1, PINS[:1])):
        for at in places:
            stud(bm, s, frame.RECEIVER, P(*at), PIN, mm(1.05), 14)


def _bars(bm):
    """The bar in the slot at the receiver's front, behind the fore-end."""
    for s in (1, -1):
        side_slab(bm, s, pts([(937.6, 70.8, 0.5), (941.5, 70.8, 0.5), (941.5, 115.2, 0.5), (937.6, 115.2, 0.5)]), mm(15), half_at_front(s) - mm(1.4), mm(0.3), steps=1)


def _mount(bm):
    side_slab(bm, 1, pts(MOUNT), frame.RECEIVER - mm(0.6), frame.RECEIVER + MOUNT_OUT, mm(0.5), steps=1)


def _mount_cuts(bm):
    x = frame.RECEIVER
    side_slab(bm, 1, pts(MOUNT_NOTCH), x + mm(1.4), x + mm(9))
    side_slab(bm, 1, pts(MOUNT_SLOT), x + mm(2.6), x + mm(9))


def _mount_rivet(bm):
    stud(bm, 1, frame.RECEIVER + MOUNT_OUT, P(*MOUNT_RIVET), mm(2.6), mm(1.15), 14)


def _catch(bm):
    catch(bm, P(*COVER_CATCH))
    mesh.slab(bm, pts(CATCH_STOP), -mm(3.4), mm(3.4), mm(0.4), steps=1)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.35, angle=50, merge=mm(0.1), segments=1, first=(_receiver_inside,), cut=_receiver_cuts)
    crease(made("Rivets", _rivets, shading.PINS, 0.2, angle=179, segments=1), 40)
    crease(made("Pins", _pins, shading.BRIGHT, 0.2, angle=179, segments=1), 40)
    made("StockLatch", STOCK.latch, shading.LATCH, 0.2, angle=179, sharp=40, segments=1, cut=STOCK.latch_cuts)
    crease(made("FrontBars", _bars, shading.LATCH, 0.2, angle=179, segments=1), 40)
    made("SightMount", _mount, steel, 0.25, angle=179, sharp=30, segments=1, cut=_mount_cuts)
    crease(made("MountRivet", _mount_rivet, shading.PINS, 0.2, angle=179, segments=1), 40)
    made("CoverCatch", _catch, shading.PINS, 0.2, segments=1)
