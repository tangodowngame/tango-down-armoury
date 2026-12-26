import os

import outdir
from weapon_kit.shipped import ShippedSets

from . import ak_options

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "magazines")
PREFIX = "MAG"

SETS = {
    "STANAG30": ("_Mag30", "_Follower", "_Rounds"),
    "STANAG30Window": ("_Mag30", "_Follower", "_Rounds"),
    "CMag100": ("_Mag100", "_Rounds"),
    "AK762Mag30": ("_Mag30", "_Rounds"),
    "AK545Mag30": ("_Mag30", "_Rounds"),
    "G3Mag20": ("_Mag20", "_Rounds"),
    "HK33Mag25": ("_Mag25", "_Rounds"),
    "FAMASMag25": ("_Mag25", "_Rounds"),
    "P90Mag50": ("_Mag50", "_Rounds"),
    "FAL20": ("_Mag20", "_Follower", "_Rounds"),
    "AUG30": ("_Body", "_Plate", "_Rounds"),
    "UMP45Mag25": ("_Mag25", "_Rounds"),
    "G36Mag30": ("_Mag30", "_Fittings", "_Rounds"),
    "SVDMag10": ("_Mag10", "_Rounds"),
    "M249Box200": ("_Box200", "_Belt"),
    "PKMBox100": ("_Box100", "_Lid", "_Flap", "_Strap", "_Belt"),
    "SG550Mag30": ("_Mag30", "_Fittings", "_Rounds"),
    "GalilMag35": ("_Mag35", "_Rounds"),
    "M14Mag20": ("_Mag20", "_Rounds"),
}
SETS.update({"AK762Mag40": ("_Mag40", "_Rounds"), "AK762Drum75": ("_Mag75", "_Rounds")})
SETS.update({o.set_name: ("_Mag30", "_Rounds") for o in ak_options.OPTIONS})
SETS["VZ58Mag30"] = ("_Mag30", "_Rounds")
SETS["Vss939Mag20"] = ("_Mag20", "_Rounds")
SETS["AK762PlasticMag30"] = ("_Mag30", "_Rounds")
SETS["MAC10Mag30"] = ("_Mag30", "_Floorplate", "_Rounds")
SETS["Vss939Mag10"] = ("_Mag10", "_Rounds")
SETS["Saiga12Mag8"] = ("_Mag8", "_Lips", "_Shells")
SETS["MP7Mag40"] = ("_Mag40", "_Fittings", "_Rounds")
SETS["MP7Mag20"] = ("_Mag20", "_Fittings", "_Rounds")
SETS["HK21Box100"] = ("_Box100", "_Belt", "_LooseBelt")
SETS["TEC9Mag32"] = ("_Mag32", "_Fittings", "_Rounds")
SETS["M82Mag10"] = ("_Mag10", "_Rounds")
SETS["TMPMag30"] = ("_Mag30", "_Rounds")
SETS["WA2000Mag6"] = ("_Mag6", "_Rounds")
SETS["SR25Mag20"] = ("_Mag20", "_Rounds")
SETS["GrozaMag20"] = ("_Mag20", "_Rounds")

BAKE = "blender -b --factory-startup --python weapons/magazines/build.py -- %s"

SHIPPED = ShippedSets(PREFIX, FOLDER, SETS, "magazine", BAKE)
home, objects, uv_path = SHIPPED.home, SHIPPED.objects, SHIPPED.uv_path
save_uvs, load_uvs, loader = SHIPPED.save_uvs, SHIPPED.load_uvs, SHIPPED.loader
