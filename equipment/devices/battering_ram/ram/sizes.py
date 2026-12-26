"""The ram's numbers in millimetres: u forward from the rear cap, v to the left, w up from the tube's axis.

Nothing here is measured from a real one."""
import math

LENGTH = 580.0
TUBE_R = 54.0
PLATE, PLATE_U, PLATE_CORNER, PLATE_CHAMFER = 65.0, 556.0, 9.0, 5.0
BAND = (492.0, 514.0)

GUARD_U = (452.0, 457.0)
GUARD_R, GUARD_TOP, GUARD_HALF, GUARD_CORNER = 66.0, 138.0, 58.0, 26.0
GUSSET_V, GUSSET_HALF, GUSSET_LONG, GUSSET_TOP = 26.0, 3.0, 29.0, 104.0

REAR_FEET = (36.0, 180.0)
REAR_GRIP, REAR_TILT = (108.0, 0.0, 118.0), math.radians(5)
REAR_BAR, REAR_BEND = 8.0, 20.0
REAR_SLEEVE, REAR_HALF = 14.0, 50.0

HINGE_U = 340.0
FRONT_UP, FRONT_SIDE = 115.0, 68.5
FRONT_BAR, FRONT_BEND = 7.0, 17.0
FRONT_SLEEVE, FRONT_HALF = 14.5, 50.0
SWING_BACK, SWING_FORWARD = 45.0, 20.0
BOSS_R, BOSS_OUT = 17.0, 59.0
EYE_R, EYE = 14.0, (60.3, 76.7)
# the stops the front handle's legs come to rest on: their distance from the hinge and their radius
STOP_AT, STOP_R, STOP_OUT = 36.0, 5.0, 72.0
STOP_GAP = math.degrees(math.asin((FRONT_BAR + STOP_R + 0.6) / STOP_AT))

# bruises on the rim of the striking plate: v, w, reach, depth
RIM_DINGS = ((-65, 22, 9, 1.8), (-24, 65, 12, 1.5), (64, 64, 14, 3.2), (65, -30, 10, 1.6), (18, -65, 13, 1.7),
             (-64, -64, 11, 2.4), (44, 65, 7, 1.1), (-65, -28, 6, 1.0))
# dents in the striking face: v, w, reach, depth
FACE_DENTS = ((-14, 9, 17, 1.3), (21, -17, 12, 1.2), (6, 34, 8, 0.9), (-37, -22, 9, 1.0), (38, 27, 10, 0.9),
              (-8, -43, 7, 0.8), (-44, 36, 6, 0.8), (50, -44, 6, 0.7), (10, -2, 5, 0.6), (-27, 26, 4, 0.7),
              (30, 4, 4, 0.6), (-52, 4, 5, 0.6))
# gouges across it: from v, w to v, w, half width, depth
FACE_GOUGES = ((-50, 14, -8, 27, 2.1, 0.8), (12, -30, 47, -12, 1.9, 0.7), (-20, -36, 2, -8, 1.7, 0.6),
               (24, 48, 41, 9, 1.8, 0.6), (-46, -46, -26, -52, 2.0, 0.7), (-4, 51, 16, 43, 1.6, 0.5))
# bruises in the tube: u, degrees round from the left side, reach, depth
TUBE_DINGS = ((236, 20, 13, 0.9), (286, 155, 11, 0.8), (412, -35, 14, 1.0), (84, -100, 16, 1.0), (520, 60, 9, 0.7),
              (150, 200, 12, 0.8), (536, -140, 11, 0.9))
