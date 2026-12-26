from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(1000), Z(480)), (-0.62, -0.62, 0.28), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(1000), Z(480)), (0.62, -0.62, 0.28), 50),
    "join_receiver": ((0, Y(700), Z(400)), (-0.34, -0.10, 0.14), 45),
    "join_front": ((0, Y(1650), Z(420)), (-0.26, -0.24, 0.08), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.FOREGRIP, frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("sister", frame.SISTER, 0.92, 0.0))
