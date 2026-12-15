from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm

BODY = [(58, 50), (600, 50), (600, 104), (58, 104)]
COVER = [(125, 46), (152, 45), (207, 41), (252, 39), (333, 38), (414, 39), (450, 41),
         (486, 44), (522, 47), (547, 47)]
COVER_BASE_ROW = 55.0
RIBS_RIGHT = [(117, 200, 72, 81), (117, 200, 87, 96), (222, 262, 72, 81), (222, 262, 87, 96),
              (340, 388, 72, 80), (340, 388, 86, 94)]
RIBS_LEFT = [(117, 262, 72, 81), (117, 262, 87, 96), (290, 388, 72, 80), (290, 388, 86, 94)]
RIB_PROUD = mm(1.1)
REAR_EARS = [(63, 52), (63, 22), (68, 12), (78, 6), (93, 4), (108, 6), (118, 12), (124, 22),
             (127, 40), (127, 52)]
FRONT_BLOCK = [(547, 25), (552, 18), (560, 14), (570, 13), (580, 15), (588, 22),
               (593, 32), (593, 47), (602, 50), (602, 72), (547, 72)]
SLOT = (230, 410)
KNOB_COL, KNOB_R, KNOB_TOP_ROW = 393.5, 14.5, 14.0
HINGE = [(37, 72), (45, 65), (62, 65), (62, 112), (40, 112), (37, 104)]


def _body(bm):
    mesh.slab(bm, [P(c, r) for c, r in BODY], -frame.RECEIVER_HALF, frame.RECEIVER_HALF,
              mm(2.0))


def _details(bm):
    for side, ribs in ((-1, RIBS_RIGHT), (1, RIBS_LEFT)):
        for c0, c1, r0, r1 in ribs:
            stadium = mesh.fillet([P(c0, r0), P(c1, r0), P(c1, r1), P(c0, r1)], mm(2.8), 3)
            x0 = side * (frame.RECEIVER_HALF - mm(1.5))
            x1 = side * (frame.RECEIVER_HALF + RIB_PROUD)
            mesh.slab(bm, stadium, min(x0, x1), max(x0, x1), mm(0.5))
    mesh.slab(bm, [P(c, r) for c, r in HINGE], -frame.RECEIVER_HALF + mm(1.0),
              frame.RECEIVER_HALF - mm(1.0), mm(1.5))


def _port_cut(bm):
    c0, c1, r0, r1 = frame.PORT
    pocket = mesh.fillet([P(c0, r0), P(c1, r0), P(c1, r1), P(c0, r1)], mm(2.0), 2)
    mesh.prism(bm, pocket, -frame.RECEIVER_HALF - mm(3), frame.RECEIVER_HALF - mm(5))


def _cover(bm):
    top = [P(c, r) for c, r in COVER]
    prof = top + [P(COVER[-1][0], COVER_BASE_ROW), P(COVER[0][0], COVER_BASE_ROW)]
    mesh.slab(bm, prof, -frame.COVER_HALF, frame.COVER_HALF, mm(1.8))


def _slot_cut(bm):
    c0, c1 = SLOT
    slot = mesh.fillet([P(c0, 30), P(c1, 30), P(c1, 44), P(c0, 44)], mm(3.0), 3)
    mesh.prism(bm, slot, -mm(3.2), mm(3.2))


def _ears(profile):
    def build(bm):
        pts = [P(c, r) for c, r in profile]
        for s in (-1, 1):
            mesh.slab(bm, pts, min(s * frame.EAR_IN, s * frame.EAR_OUT),
                      max(s * frame.EAR_IN, s * frame.EAR_OUT), mm(1.0))
    return build


def _rear_sight(bm):
    _ears(REAR_EARS)(bm)
    mesh.slab(bm, [P(66, 52), P(124, 52), P(124, 36), P(66, 36)], -frame.EAR_IN - mm(0.5),
              frame.EAR_IN + mm(0.5), mm(1.0))
    mesh.slab(bm, [P(86, 36), P(100, 36), P(100, 16), P(86, 16)], -mm(5.5), mm(5.5), mm(0.8))


def _rear_aperture_cut(bm):
    mesh.lathe(bm, [(0, mm(1.4)), (mm(13), mm(1.4))], (-mm(6.5), Y(93), Z(22)), (1, 0, 0), 12)


def _front_sight(bm):
    pts = [P(c, r) for c, r in FRONT_BLOCK]
    for s in (-1, 1):
        mesh.slab(bm, pts, min(s * frame.EAR_IN, s * frame.EAR_OUT),
                  max(s * frame.EAR_IN, s * frame.EAR_OUT), mm(1.0))
    mesh.slab(bm, [P(549, 72), P(602, 72), P(602, 44), P(549, 44)], -frame.EAR_IN - mm(0.3),
              frame.EAR_IN + mm(0.3), mm(1.0))
    mesh.slab(bm, [P(565, 44), P(574, 44), P(573, 22), P(566, 22)], -mm(1.3), mm(1.3), mm(0.3))


def _bolt(bm):
    c0, c1, r0, r1 = frame.PORT
    mesh.slab(bm, [P(c0 + 1, r0 + 1), P(c1 - 1, r0 + 1), P(c1 - 1, r1 - 1), P(c0 + 1, r1 - 1)],
              -frame.RECEIVER_HALF + mm(6.0), frame.RECEIVER_HALF - mm(8.0), mm(1.5))


def _knob(bm):
    y = Y(KNOB_COL)
    r = frame.px(KNOB_R)
    base = Z(40)
    top = Z(KNOB_TOP_ROW)
    mesh.cylinder(bm, (0, y, Z(48)), (0, y, base + mm(2)), mm(2.8), 12)
    mesh.lathe(bm, [(0, 0), (0, r - mm(1)), (mm(1), r), (top - base - mm(1), r),
                    (top - base, r - mm(1.2)), (top - base, 0)], (0, y, base), (0, 0, 1), 24)


def _swivel(bm):
    x = frame.RECEIVER_HALF + mm(2.0)
    y, z = P(410, 60)
    mesh.cylinder(bm, (frame.RECEIVER_HALF - mm(1), y, z), (x + mm(1.5), y, z), mm(3.2), 12)
    loop = [(x, y + mm(dy), z - mm(dz)) for dy, dz in
            ((2, 2), (5, 5), (6, 12), (4, 19), (0, 21), (-4, 19), (-6, 12), (-5, 5), (-2, 2))]
    mesh.sweep(bm, loop, mm(1.3), 8)


def build():
    body = part("UZI_Receiver", "Base", _body, "UZI_Steel")
    finish(body, mm(0.5), segments=1, cut=_port_cut)
    details = part("UZI_ReceiverDetail", "Base", _details, "UZI_Steel", parent=body)
    finish(details, mm(0.3), segments=1)
    cover = part("UZI_Cover", "Base", _cover, "UZI_Steel", parent=body)
    finish(cover, mm(0.5), segments=1, cut=_slot_cut)
    rear = part("UZI_RearSight", "Base", _rear_sight, "UZI_Steel", parent=body)
    finish(rear, mm(0.4), segments=1, cut=_rear_aperture_cut)
    front = part("UZI_FrontSight", "Base", _front_sight, "UZI_Steel", parent=body)
    finish(front, mm(0.4), segments=1)
    c0, c1, r0, r1 = frame.PORT
    bolt = part("UZI_Bolt", "Base", _bolt, "UZI_Blued",
                origin=(0.0, Y((c0 + c1) / 2), Z((r0 + r1) / 2)), parent=body)
    finish(bolt, mm(0.4), segments=1)
    knob = part("UZI_CockingKnob", "Base", _knob, "UZI_Blued",
                origin=(0.0, Y(KNOB_COL), Z(40)), parent=body)
    finish(knob, mm(0.3), segments=1)
    swivel = part("UZI_SlingSwivel", "Base", _swivel, "UZI_Blued", parent=body)
    finish(swivel, mm(0.2), segments=1)
    return body
