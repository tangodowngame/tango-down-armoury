"""One side picture, turned level and enlarged to 0.25 mm a pixel with the bore on row 400: the left
side of an HK21 with the HK21E's furniture and the 450 mm barrel. K is the master frame. The HK21E's
handguard is 94 mm longer in front of the cocking handle's place, so everything ahead of that is read
from the same picture through F, which stands 94 mm further forward. The rear half is the G3's: G3 is
its picture, laid on the first of the stock's cross pins."""
import os

from magazines import hk21_100
from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.hk_rifle import G3_BORE_ROW, Maker, placed, points
from weapon_kit.mesh import mm_ as mm

WEAPON = "hk21"
OVERALL = 1.140
MUZZLE, BUTT = -368.0, 4192.0
BORE = 400.0
LONGER = mm(94)
PICTURE = os.path.join(live.main_tree(), "refs", "heckler-koch-hk21", "images", "imfdb-03-HK21-E.jpg")
LEVELLED = live.out(WEAPON, "levelled.png")
K = Frame(LEVELLED, 4760, 1000, MUZZLE, BUTT, OVERALL, 2828.7, 651.3)
F = Frame(None, 0, 0, MUZZLE, BUTT, OVERALL, K.grip_col + LONGER / K.px(1), K.grip_row)
G3 = placed((1444, G3_BORE_ROW), K.P(2960, BORE))
P, Y, Z = K.P, K.Y, K.Z

BORE_Z, TUBE_Z = Z(BORE), Z(291)
TUBE_R = mm(8.5)
MUZZLE_Y = Y(MUZZLE)
BARREL = mm(560)
BREECH_Y = Y(1952)
BARREL_FRONT = BREECH_Y - BARREL

# (x, z) in mm from the bore, crown to floor: the G3's own section
SECTION = [(0.0, 36.6), (2.6, 36.3), (5.4, 35.2), (8.4, 32.8), (10.4, 30.0), (12.1, 27.6),
           (12.5, 25.0), (12.0, 22.0), (11.4, 20.6), (8.7, 18.8), (7.8, 16.6),
           (10.9, 15.0), (13.8, 12.0), (15.6, 9.0), (17.4, 5.6), (18.3, 2.0), (18.3, -5.5),
           (18.1, -7.8), (17.4, -10.4), (13.8, -17.0)]
RECEIVER_HALF = mm(18.3)
FEED_HALF = mm(18.5)
HOUSING_HALF = mm(14.5)
ARM_HALF = mm(15.6)
JACKET_R = mm(22.0)
RING_Y, RING_R = F.Y(620), mm(11.4)

# the feedway: the rounds' centre line, their case heads, and the ramp the belt comes in over
ROUND_Z, HEAD_Y = Z(473), Y(2301)
RAMP_X, RAMP_R = hk21_100.RAMP_X, hk21_100.RAMP_R
BOX_AT = (0.0, HEAD_Y - hk21_100.HEAD_Y, ROUND_Z - hk21_100.FEED_Z)

BOX, BELT, LOOSE = hk21_100.COLLECTION, "Belt_HK21", "Belt_Loose"
OPTIONS = (LOOSE,)
COLLECTIONS = ("Base", BOX, BELT, LOOSE, "Cutters")
ROOT = "hk21_master"
PREFIX = "HK21"
made = Maker(PREFIX)


def pts(line, f=K):
    return points(f, line)
