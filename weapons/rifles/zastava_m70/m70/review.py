from weapon_kit.review import Beside, Review

from . import frame, picture

Y, Z = frame.Y, frame.Z


class SquaredReview(Review):
    """Compares with the picture once it is squared up."""

    def compare(self, rendered, path):
        f = self.frame
        picture.square(frame.PICTURE, f.reference, f.ref_w, f.ref_h)
        return super().compare(rendered, path)


THREEQ = ((0, Y(500), Z(130)), (-0.85, -0.85, 0.40), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(500), Z(130)), (0.85, -0.85, 0.40), 50),
    "join_receiver": ((0, Y(400), Z(110)), (-0.34, -0.10, 0.14), 45),
    "join_receiver_left": ((0, Y(400), Z(110)), (0.34, -0.10, 0.14), 45),
    "join_hinge": ((0, Y(280), Z(120)), (-0.20, 0.14, 0.08), 45),
    "join_butt": ((0, Y(40), Z(150)), (-0.24, 0.24, 0.10), 45),
    "join_front": ((0, Y(700), Z(85)), (-0.24, -0.16, 0.10), 45),
    "detail_sight": ((0, Y(480), Z(60)), (-0.14, 0.14, 0.12), 45),
    "detail_muzzle": ((0, Y(860), Z(80)), (-0.16, -0.22, 0.08), 45),
}
REVIEW = SquaredReview(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                       beside=Beside("m70ab3", frame.SISTER, 0.955, 0.0))
