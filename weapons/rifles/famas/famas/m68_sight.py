"""The M68 on a saddle over the carry handle, clear above the gun's own sights."""
from attachments import cco
from weapon_kit import handle_mount

from . import frame, shading
from .frame import Y, handle_top, made, mm

FRONT_Y = Y(1235)
SEAT = tuple(FRONT_Y + y for y in cco.FOOT_Y)
ENDS = tuple((y, handle_top(y)) for y in (SEAT[0] - mm(22), SEAT[1] + mm(16)))
SEAT_Z = max(handle_top(y) for y in SEAT) + mm(4.4)
AXIS_Z = SEAT_Z + cco.FOOT


def _mount(bm):
    handle_mount.saddle(bm, ENDS, frame.HANDLE_HALF, (*SEAT, mm(12.0)), SEAT_Z,
                        bolts=(ENDS[0][0] + mm(9), ENDS[1][0] - mm(9)))


def build():
    mount = made.into(frame.SIGHT)("M68Mount", _mount, shading.STEEL, 0.3,
                                   (0.0, sum(SEAT) / 2, SEAT_Z), segments=1, angle=60)
    cco.place(frame.SIGHT, frame.PREFIX, (0.0, FRONT_Y, AXIS_Z), parent=mount)
