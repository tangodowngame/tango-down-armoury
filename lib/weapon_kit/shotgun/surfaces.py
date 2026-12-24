"""Finishes and markings the shotguns share."""
import bpy

from .. import markings, shading
from ..hk_rifle.marks import Engraving

BRIGHT = dict(shading.FINISHES["Blued"], base=(0.17, 0.17, 0.172), rough=(0.30, 0.42), metal=0.95,
              wear_col=(0.32, 0.32, 0.32), wear=0.3, grime=0.3, micro="fine")
HULL = dict(shading.FINISHES["Polymer"], base=(0.20, 0.012, 0.010), rough=(0.38, 0.52),
            wear_col=(0.28, 0.05, 0.04), wear=0.3, grime=0.3)
ALLOY = dict(shading.FINISHES["Anodised"], base=(0.020, 0.020, 0.0225), rough=(0.46, 0.58),
             wear_col=(0.22, 0.22, 0.225), micro="mottle")
KNURLS = 64


def finishes(steel, furniture=shading.FINISHES["Furniture"], alloy=ALLOY, **more):
    return {"Steel": steel, "Alloy": alloy, "Furniture": furniture,
            "Rubber": shading.FINISHES["Rubber"], "Bright": BRIGHT,
            "Brass": shading.FINISHES["Brass"], "Hull": HULL, **more}


def engraving(decal, skin_x):
    """Cut and unpainted: no fill is asked for, so the red line's height does not matter."""
    return Engraving(decal, skin_x, -1.0)


def knurl(y0, y1, depth=0.9):
    """A height: straight knurling round a turned part between two distances along its axis, on
    objects with the "knurl" property. The part's origin must stand on that axis."""
    def height(g, co):
        xyz = markings.xyz(g, co)
        ridges = g.math("SINE", g.math("MULTIPLY", g.math("ARCTAN2", xyz["Z"], xyz["X"]),
                                       float(KNURLS)))
        band = shading.band(g, xyz["Y"], y0, y1, 0.0002)
        return g.math("MULTIPLY", g.math("MULTIPLY", g.ramp(ridges, -0.4, 0.4), depth),
                      g.math("MULTIPLY", band, g.attr("knurl")))
    return height


def set_properties(prefix, rub, marked=(), knurled=()):
    """rub: how much hands wear each part, 0 to 1."""
    for name, value in rub.items():
        bpy.data.objects[prefix + "_" + name]["rub"] = value
    for names, prop in ((marked, "markings"), (knurled, "knurl")):
        for name in names:
            bpy.data.objects[prefix + "_" + name][prop] = 1
