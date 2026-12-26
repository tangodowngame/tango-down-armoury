"""The laminated window: clear faces, and a dark bonded edge that shows how thick it is from either side."""
from . import frame as F
from .shapes import Piece, rrect

SOLID, CLEAR, EDGE = 0, 1, 2


def glass(hi):
    (hw, hh), (iw, ih), t = F.GLASS, F.FRAME_INNER, F.GLASS_HALF
    n = 10 if hi else 3
    rows = [(iw - 2.5, ih - 2.5, 8.0, t), (hw, hh, 12.0, t), (hw, hh, 12.0, -t), (iw - 2.5, ih - 2.5, 8.0, -t)]
    return Piece().loft([(rrect(w, h, r, n), d) for w, h, r, d in rows], F.shifted(0.0, F.WINDOW_V), caps=(True, True),
                        kinds=(EDGE, CLEAR)).outward((0, 1, 0))
