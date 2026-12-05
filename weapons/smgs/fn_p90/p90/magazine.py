from magazines import p90_50
from magazines import shading as magazine_shading

from . import frame

mat = magazine_shading.material


def build():
    return p90_50.place(p90_50.well_matrix(frame.MAG_CATCH), mat("P90Smoke"), mat("Brass"),
                        mat("Copper"))
