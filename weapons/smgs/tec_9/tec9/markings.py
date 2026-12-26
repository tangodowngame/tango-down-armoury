"""What is moulded in the lower. The maker's name, town and badge are left out."""
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

# rows of the picture for the foot of each line, its text and letter height
PANEL = (328.0, 174.0, 396.5, 228.0)
LINES = (("CALIBER", 188.0, 2.3), ("9MM LUGER", 200.5, 2.5), ("MODEL TEC-9", 212.5, 2.5), ("SEMI-AUTO", 224.0, 2.3))
WARNING = ((584.0, 125.5, 628.0, 136.0), (550.0, 135.0, 652.0, 147.5))
CHEQUER = ((597, 249), (600, 245), (606, 244), (650, 250), (662, 256), (672, 266), (681, 287), (695, 325), (711, 363), (711.5, 369), (707, 373), (650, 380.5), (644, 378), (640, 372))
BADGE = (606.5, 199.0, 18.5)

_made = {}


def _box(d, box):
    c0, r0, c1, r1 = box
    d.shape([(Y(c0), Z(r1)), (Y(c1), Z(r1)), (Y(c1), Z(r0)), (Y(c0), Z(r0))], 0.0, 0.0, 1.0)


def _window(c0, r0, c1, r1):
    return Y(c0), Z(r1), Y(c1) - Y(c0), Z(r0) - Z(r1)


def _left():
    """Sunk panels, and in the filled channel the letters that stand in them."""
    d = Decal(PREFIX + "_MarksLeft", _window(322, 120, 660, 232))
    for box in (PANEL, *WARNING):
        _box(d, box)
    middle = Y((PANEL[0] + PANEL[2]) / 2)
    for text, row, size in LINES:
        d.text([text], middle, Z(row) + mm(size), height=mm(size), filled=True, spacing=1.08)
    for text, row, size, (c0, _, c1, _) in (("WARNING", 134.0, 2.8, WARNING[0]), ("READ MANUAL BEFORE USE", 144.4, 2.35, WARNING[1])):
        d.text([text], Y((c0 + c1) / 2), Z(row) + mm(size), height=mm(size), filled=True, spacing=0.98)
    return d


def _grip():
    """On both sides: the chequered field and the round recess over it."""
    d = Decal(PREFIX + "_MarksGrip", _window(580, 176, 720, 386))
    line = [(Y(c), Z(r)) for c, r in CHEQUER]
    d.shape(line, 0.0, 0.0, 1.0, filled=True)
    c, r, size = BADGE
    d.dot(Y(c), Z(r), size * 0.00043)
    return d


def decal(which):
    if which not in _made:
        _made[which] = {"left": _left, "grip": _grip}[which]()
    return _made[which]


def names():
    return [PREFIX + "_MarksLeft", PREFIX + "_MarksGrip"]
