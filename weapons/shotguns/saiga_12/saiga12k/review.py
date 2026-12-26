from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(860), Z(170)), (-0.85, -0.85, 0.40), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(860), Z(170)), (0.85, -0.85, 0.40), 50),
    "join_receiver": ((0, Y(740), Z(100)), (-0.34, -0.10, 0.14), 45),
    "join_receiver_left": ((0, Y(740), Z(100)), (0.34, -0.10, 0.14), 45),
    "join_front": ((0, Y(1250), Z(90)), (-0.24, -0.16, 0.10), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0, beside=Beside("wp01_left", frame.LEFT, 0.910, 0.0))
