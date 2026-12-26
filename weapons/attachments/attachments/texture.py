import os

import outdir
from weapon_kit.shipped import ShippedSets

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "attachments")
PREFIX = "ATT"

SETS = {
    "CCO": ("_SightM68", "_M68Riser"),
    "RifleCan": ("_RifleCan",),
    "PistolCan": ("_PistolCan", "_PistolThread"),
    "Scope4x24": ("_Scope4x24", "_Scope4x24Rings"),
    "Foregrip": ("_Foregrip", "_ForegripClamp"),
    "PSO1": ("_PSO1", "_PSO1Mount", "_PSO1Dials", "_PSO1Fittings", "_PSO1Eyecup"),
    "DayScope56": ("_DayScope56", "_DayScope56Mount", "_DayScope56Dials"),
    "Scope3x9": ("_Scope3x9", "_Scope3x9Rings", "_Scope3x9Dials"),
    "Scope10x": ("_Scope10x", "_Scope10xRings", "_Scope10xDials"),
}
BAKE = "blender -b --factory-startup --python weapons/attachments/build.py -- %s"

SHIPPED = ShippedSets(PREFIX, FOLDER, SETS, "attachment", BAKE)


def fit(name, prefix):
    """The entries a gun's TextureSets needs to load a shared attachment."""
    return dict(sets={name: SHIPPED.objects(name, prefix)}, homes={name: SHIPPED.home()},
                shipped={name: SHIPPED.loader(name)})
