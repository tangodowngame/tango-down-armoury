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

VARIANT_EXPOSURE = 1.5
VARIANT_WHOLE = {
    "side_right": ((-2, 0, 0), 0.0), "side_left": ((2, 0, 0), 0.0),
    "threequarter": ((-0.95, -0.75, 0.42), 45), "threequarter_rear": ((0.85, 0.95, 0.45), 45),
    "front": ((0, -2, 0), 0.24), "rear": ((0, 2, 0), 0.24), "top": ((0, 0, 2), 0.0),
    "underside": ((0, 0, -2), 0.0),
}
VARIANT_CLOSEUPS = {
    "M4A1": {},
    "M16A4": {
        "join_stock": ((0, 0.055, 0.055), (-0.20, 0.10, 0.07), 50),
        "join_stock_under": ((0, 0.055, 0.040), (0.16, 0.10, -0.14), 50),
        "butt": ((0, 0.300, 0.018), (0.14, 0.30, 0.05), 50),
        "butt_square": ((0, 0.318, 0.018), (0.0, 0.40, 0.0), 60),
        "swivel": ((0, 0.275, -0.045), (0.16, -0.05, -0.08), 50),
        "join_handguard_rear": ((0, -0.180, 0.063), (-0.20, -0.08, 0.08), 50),
        "join_handguard_front": ((0, -0.465, 0.068), (-0.20, -0.12, 0.06), 50),
        "vents": ((0, -0.300, 0.080), (-0.10, -0.10, 0.22), 50),
        "muzzle": ((0, -0.670, 0.063), (-0.05, -0.14, 0.03), 60),
        "marks_left": ((0.018, -0.070, 0.030), (0.30, 0.0, 0.02), 65),
        "marks_right": ((-0.019, -0.010, 0.042), (-0.20, 0.0, 0.02), 80),
    },
}


def variant_review(scene, out, variant, show_options):
    from weapon_kit import studio
    os.makedirs(out, exist_ok=True)
    studio.setup(scene, samples=48)
    scene.view_settings.exposure = VARIANT_EXPOSURE
    lo, hi = REVIEW.bounds()
    c = (lo + hi) / 2
    for name, (d, size) in VARIANT_WHOLE.items():
        across = size if size and size < 1 else (hi.y - lo.y) * 1.04
        path = os.path.join(out, name + ".png")
        if size > 1:
            studio.look(scene, path, c, d, lens=size, w=1800, h=1000)
            continue
        up = (1, 0, 0) if d[2] else (0, 0, 1)
        kr.camera(scene, c + Vector(d), c, ortho=across, up=up)
        kr.render(scene, path, *((1000, 1000) if d[1] else (2000, 700)))
    for name, (t, off, lens) in VARIANT_CLOSEUPS[variant].items():
        studio.look(scene, os.path.join(out, name + ".png"), t, off, lens=lens, w=1400, h=900)
    show_options("Sight_M68", "Muzzle_KAC_QD", "Mag_CMag")
    studio.look(scene, os.path.join(out, "options.png"), c, (-0.95, -0.75, 0.42), lens=42,
                w=1800, h=1000)
    show_options()
    scene.view_settings.exposure = 0.0
    studio.cleanup(scene)
