from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import barrel, frame, receiver, sights, trigger_group
from .frame import P, Y, mm, px

COLLECTION = "Receiver_K"
BARREL = mm(140)
MUZZLE_Y = frame.CHAMBER_Y - BARREL
SHIFT = MUZZLE_Y - frame.MUZZLE_Y
BLOCK_REAR_Y = Y(sights.BLOCK[1]) + SHIFT
FRONT_POST_Y = frame.FRONT_POST_Y + SHIFT
FRONT_COL = frame.GRIP_COL + (BLOCK_REAR_Y + mm(0.5)) / px(1)
HANDLE_SHIFT = BLOCK_REAR_Y + mm(5) - Y(receiver.SLOT[0])
HANDLE_ORIGIN = (0.0, Y(120) + HANDLE_SHIFT, frame.TUBE_Z)
HOUSING_BOTTOM_ROW = 132
HOOD_SEGS = 24
REAR_COL = trigger_group.REAR_COL + trigger_group.REAR_INTO


def _moved(dy):
    return Matrix.Translation((0.0, dy, 0.0))


def _receiver(bm):
    receiver._receiver(bm, FRONT_COL)


def _receiver_cuts(bm):
    receiver._receiver_cuts(bm)
    z = frame.TUBE_Z
    y0, y1 = Y(receiver.SLOT[0]) + HANDLE_SHIFT, Y(receiver.SLOT[1]) + HANDLE_SHIFT
    h = mm(2.7)
    slot = [(y0, z - h), (y1, z - h), (y1, z + mm(7.5)), (y1 - px(receiver.NOTCH), z + mm(7.5)),
            (y1 - px(receiver.NOTCH), z + h), (y0, z + h)]
    mesh.prism(bm, mesh.fillet(slot, mm(1.2), segs=2), mm(2.5), receiver.ARC_R + mm(4))


def _handle(bm):
    with mesh.transformed(bm, _moved(HANDLE_SHIFT)):
        receiver._cocking_handle(bm)


def _front(bm):
    with mesh.transformed(bm, _moved(SHIFT)):
        sights._front(bm, hood_segs=HOOD_SEGS)


def _barrel(bm):
    barrel._barrel(bm, MUZZLE_Y)


def _housing(bm):
    rear = [P(290, 97), P(REAR_COL, 96.5), P(REAR_COL, HOUSING_BOTTOM_ROW),
            P(trigger_group.BACK_STRAP[6][0], HOUSING_BOTTOM_ROW)]
    trigger_group._housing(bm, rear)


def build():
    rec = part("MP5K_Receiver", COLLECTION, _receiver, "MP5_Steel")
    rec["rub"] = 0.4
    finish(rec, mm(0.7), segments=2, angle=50, cut=_receiver_cuts)
    handle = part("MP5K_CockingHandle", COLLECTION, _handle, "MP5_Steel", origin=HANDLE_ORIGIN)
    handle["rub"] = 1.0
    finish(handle, mm(0.4), segments=2, angle=50)
    finish(part("MP5K_FrontSight", COLLECTION, _front, "MP5_Steel"), mm(0.4), segments=1,
           angle=50)
    b = part("MP5K_Barrel", COLLECTION, _barrel, "MP5_Blued")
    b["rub"] = 1.0
    finish(b, mm(0.35), segments=1, angle=50)
    housing = part("MP5K_TriggerHousing", COLLECTION, _housing, "MP5_Furniture")
    housing["stipple"], housing["markings"] = 2.0, 1.0
    finish(housing, mm(0.6), segments=1, angle=50, cut=trigger_group._housing_cuts)
