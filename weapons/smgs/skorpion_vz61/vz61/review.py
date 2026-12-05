from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def gun_in_picture(rgb):
    saturation = rgb.max(axis=2) - rgb.min(axis=2)
    return (rgb.mean(axis=2) < 0.6) | (saturation > 0.22)


JOINS = {
    "join_nose": ((0, Y(250), Z(170)), (-0.10, -0.12, 0.05), 45),
    "join_mag_well": ((0, Y(640), Z(310)), (-0.14, -0.10, -0.12), 45),
    "join_mag_well_left": ((0, Y(640), Z(310)), (0.16, -0.06, -0.08), 45),
    "join_grip": ((0, Y(1100), Z(340)), (0.16, 0.06, -0.10), 45),
    "join_trigger": ((0, Y(870), Z(400)), (-0.13, 0.02, -0.06), 45),
    "join_hinge": ((0, Y(1235), Z(130)), (-0.12, 0.10, 0.08), 45),
    "join_butt_loops": ((0, Y(110), Z(240)), (-0.14, -0.14, 0.06), 45),
    "join_sights_top": ((0, Y(700), Z(60)), (-0.10, -0.18, 0.16), 35),
    "three_quarter": ((0, Y(640), Z(300)), (-0.42, -0.34, 0.24), 50),
    "three_quarter_left": ((0, Y(640), Z(300)), (0.42, 0.34, 0.22), 50),
}

REVIEW = Review(frame.FRAME, ("Base", "Stock", "Mag_20"), joins=JOINS,
                beside=Beside("imfdb01", frame.RIGHT_REFERENCE, 0.94, 0.0),
                threeq=JOINS["three_quarter"], reference_mask=gun_in_picture)
