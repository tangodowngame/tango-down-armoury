from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(900), Z(170)), (-0.85, -0.85, 0.40), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(900), Z(170)), (0.85, -0.85, 0.40), 50),
    "join_receiver": ((0, Y(720), Z(110)), (-0.34, -0.10, 0.14), 45),
    "join_receiver_left": ((0, Y(720), Z(110)), (0.34, -0.10, 0.14), 45),
    "join_front": ((0, Y(1400), Z(95)), (-0.24, -0.16, 0.10), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("ak103_first", frame.SISTER, 0.943, 0.0))
