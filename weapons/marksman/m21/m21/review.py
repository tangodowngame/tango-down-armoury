from weapon_kit import build as kit
from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(2350), Z(260)), (-0.95, -0.95, 0.42), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(2350), Z(260)), (0.95, -0.95, 0.42), 50),
    "join_receiver": ((0, Y(1850), Z(190)), (-0.34, -0.12, 0.16), 45),
    "join_receiver_left": ((0, Y(1850), Z(190)), (0.34, -0.12, 0.16), 45),
    "join_stock": ((0, Y(800), Z(420)), (-0.42, 0.20, 0.14), 45),
    "join_butt": ((0, Y(220), Z(520)), (-0.24, 0.26, 0.10), 45),
    "join_front": ((0, Y(3620), Z(210)), (-0.24, -0.14, 0.06), 45),
    "detail_muzzle": ((0, Y(4560), Z(150)), (-0.16, -0.20, 0.07), 45),
}


class PlainSide(Review):
    """The picture traced is of the plain rifle, so the outline is compared without the telescope."""

    def side(self, scene, path, whole=False):
        kit.show([frame.SCOPE], False)
        out = super().side(scene, path, whole)
        kit.show([frame.SCOPE], True)
        return out


REVIEW = PlainSide(frame.FRAME, ("Base", frame.MAG, frame.SCOPE), joins=JOINS, threeq=THREEQ, scale=0.5,
                   beside=Beside("wp05", frame.OTHER_SIDE, 0.91, 0.0))
