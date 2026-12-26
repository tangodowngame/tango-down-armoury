"""Sizes in millimetres: x runs from wrist to wrist, v along the block towards its strap mouths, w along the forearms.

The right-hand strap is drawn; the left one is the same strap turned half round about v.
"""
WIDTH, THICK = 9.0, 1.6
TIP_WIDTH, TIP_THICK, TAPER = 5.4, 1.1, 26.0

BLOCK_X, BLOCK_V, BLOCK_W = 30.0, 25.0, 12.6
SLOT_X, SLOT = 7.2, (2.6, 10.0)
ROOT_X, BOSS = 12.2, 2.0          # the strap grows out of a boss this long
STRAIGHT = BLOCK_V / 2 + BOSS     # straps run straight this far either side of the block's middle

OPEN_BORE, OPEN_CENTRE, OPEN_TAIL = 104.0, 59.0, 22.0
WRIST_X, WRIST_V, WRIST_CENTRE = 48.0, 60.0, 42.0

PITCH = 2.8                       # strap to strap in the folded bundle
BAND_V = 42.0
BAND_WIDTH, BAND_THICK = 3.6, 1.1

RIDGE_PITCH, RIDGE_DEPTH, RIDGES_FROM = 1.4, 0.45, 34.0
