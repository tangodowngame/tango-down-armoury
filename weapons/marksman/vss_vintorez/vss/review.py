from weapon_kit.review import Review

from . import frame

Y, Z = frame.Y, frame.Z

THREEQ = ((0, Y(1270), Z(430)), (-0.80, -0.80, 0.36), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(1270), Z(430)), (0.80, -0.80, 0.36), 50),
    "join_receiver": ((0, Y(1040), Z(420)), (-0.36, -0.14, 0.14), 45),
    "join_stock": ((0, Y(560), Z(570)), (-0.40, 0.14, 0.16), 45),
    "join_stock_left": ((0, Y(560), Z(570)), (0.40, 0.14, 0.16), 45),
    "detail_grip": ((0, Y(930), Z(600)), (-0.16, -0.20, 0.04), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.MAG, frame.SCOPE), joins=JOINS, threeq=THREEQ, scale=1.0)
