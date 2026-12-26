"""The white POLICE panel for the front."""
from . import frame as F
from .shapes import Piece, rrect


def plate(hi):
    u, v, hw, hh = F.PANEL
    top = F.PANEL_TOP
    rows = [(hw, hh, 6.0, F.FACE - 1.0), (hw, hh, 6.0, top - 0.6), (hw - 0.6, hh - 0.6, 5.4, top)] if hi \
        else [(hw, hh, 6.0, F.FACE - 1.0), (hw, hh, 6.0, top)]
    return Piece().loft([(rrect(w, h, r, 8 if hi else 2), d) for w, h, r, d in rows], F.shifted(u, v)).outward((0, 1, 0))
