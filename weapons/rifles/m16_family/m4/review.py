import os

from mathutils import Vector

from weapon_kit import review as kr
from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z

JOINS = {
    "join_pins_left": ((0, Y(1430), Z(520)), (0.33, 0.0, 0.03), 40),
    "join_pins_right": ((0, Y(1430), Z(520)), (-0.33, 0.0, 0.03), 40),
    "join_slip_ring": ((0, frame.RECEIVER_FRONT_Y - 0.02, frame.BORE_Z), (-0.12, 0.08, 0.06), 50),
    "join_mag_well": ((0, Y(1730), Z(860)), (-0.14, -0.12, -0.16), 45),
    "join_mag_well_front": ((0, Y(1730), Z(800)), (0.0, -0.25, -0.05), 50),
    "join_stock_tube": ((0, Y(760), Z(560)), (-0.15, -0.05, -0.18), 40),
    "join_stock_tube_left": ((0, Y(800), Z(480)), (0.2, -0.08, 0.06), 40),
    "join_grip": ((0, Y(1100), Z(800)), (0.18, 0.05, -0.12), 45),
    "join_carry_handle": ((0, Y(1500), Z(250)), (-0.18, -0.12, 0.14), 40),
    "join_fsb": ((0, Y(3020), Z(300)), (-0.15, -0.05, 0.08), 50),
    "three_quarter": ((0, Y(2000), Z(550)), (-0.55, -0.45, 0.35), 50),
    "three_quarter_left": ((0, Y(2000), Z(550)), (0.55, 0.45, 0.30), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS,
                beside=Beside("owner6", frame.LEFT_REFERENCE, 0.95, 0.036),
                threeq=JOINS["three_quarter"])

CLOSEUPS = {
    "m68_on_handle": ((0, -0.110, 0.140), (-0.20, -0.10, 0.10), 50),
    "m68_on_handle_left": ((0, -0.110, 0.140), (0.22, 0.06, 0.06), 50),
    "m68_mount_front": ((0, -0.090, 0.128), (-0.05, -0.20, 0.03), 60),
    "kac_can": ((0, -0.580, frame.BORE_Z), (-0.20, -0.12, 0.08), 50),
    "kac_muzzle_front": ((0, -0.665, frame.BORE_Z), (0.0, -0.20, 0.0), 50),
    "kac_muzzle_threeq": ((0, -0.665, frame.BORE_Z), (-0.13, -0.14, 0.06), 50),
    "m68_knob_under": ((0, -0.084, 0.112), (-0.16, 0.0, -0.03), 50),
    "m68_from_behind": ((0, -0.100, 0.160), (0.0, 0.30, 0.02), 50),
    "kac_can_rear": ((0, -0.500, frame.BORE_Z), (-0.12, 0.10, 0.05), 60),
    "torch_left": ((0.03, -0.330, 0.063), (0.28, -0.05, 0.06), 50),
    "torch_front": ((0.03, -0.380, 0.063), (0.10, -0.25, 0.04), 50),
    "torch_top": ((0.03, -0.320, 0.063), (0.02, 0.0, 0.30), 50),
    "cmag_threeq": ((0, -0.110, -0.010), (-0.40, 0.32, 0.02), 45),
    "cmag_front": ((0, -0.110, -0.010), (-0.12, -0.48, 0.02), 45),
}
WINDOW_SHOTS = {
    "stanag_window_left": ((0, -0.105, -0.050), (0.30, -0.06, 0.02), 50),
    "stanag_window_right": ((0, -0.105, -0.050), (-0.30, -0.06, 0.02), 50),
    "stanag_window_close": ((0.01, -0.100, -0.045), (0.12, -0.02, 0.01), 50),
}
ORTHO = {
    "cmag_rear_ortho": ((0, 2, 0), (0, -0.110, -0.040), 0.32, (0, 0, 1)),
    "cmag_side_ortho": ((2, 0, 0), (0, -0.110, -0.040), 0.32, (0, 0, 1)),
}


def closeups(scene, out, shots=None):
    os.makedirs(out, exist_ok=True)
    kr._setup(scene, transparent=False)
    for name, (t, off, lens) in (shots or CLOSEUPS).items():
        t = Vector(t)
        kr.camera(scene, t + Vector(off), t, lens=lens)
        kr.render(scene, os.path.join(out, name + ".png"), 1400, 900)
    for name, (d, t, size, up) in ({} if shots else ORTHO).items():
        t = Vector(t)
        kr.camera(scene, t + Vector(d), t, ortho=size, up=up)
        kr.render(scene, os.path.join(out, name + ".png"), 1000, 1000)
