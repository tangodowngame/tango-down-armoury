from weapon_kit import shading as kit

from . import ak545, ak762, ak_marks, ak_options
from . import ak762_rpk
from . import ak762_plastic
from . import mac10_30
from . import saiga12_8
from . import mp7_46x30
from . import hk21_100
from . import tec9_32
from . import m82_10
from . import tmp_30
from . import wa2000_6
from . import sr25_20
from . import groza_20

PREFIX = "MAG"

FINISHES = {
    "MagAlu": dict(base=(0.036, 0.040, 0.036), rough=(0.58, 0.74), metal=0.0,
                   wear_col=(0.40, 0.40, 0.41), wear_rough=0.32, wear=0.15,
                   grime=0.5, peel=0.15, micro="fine"),
    "Follower": dict(base=(0.12, 0.10, 0.06), rough=(0.55, 0.70), metal=0.0,
                     wear_col=(0.15, 0.13, 0.08), wear_rough=0.45, wear=0.3,
                     grime=0.6, peel=0.2, micro="fine"),
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0,
                  wear_col=(0.66, 0.48, 0.20), wear_rough=0.2, wear=0.3, grime=0.5,
                  peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0,
                   wear_col=(0.60, 0.32, 0.18), wear_rough=0.22, wear=0.3, grime=0.5,
                   peel=0.1),
    "MagSteel": kit.FINISHES["MagSteel"],
    "HK33Steel": dict(kit.FINISHES["MagSteel"]),
    "FAMASAlloy": dict(kit.FINISHES["MagSteel"], base=(0.046, 0.046, 0.049),
                       rough=(0.42, 0.56)),
    "AKSteel": dict(kit.FINISHES["MagSteel"]),
    "AKEnamel": dict(base=(0.037, 0.036, 0.033), rough=(0.42, 0.58), metal=0.0,
                     wear_col=(0.24, 0.24, 0.235), wear_rough=0.32, wear=1.0,
                     grime=0.7, peel=0.5, micro="peel"),
    "AKPlum": dict(base=(0.040, 0.011, 0.015), rough=(0.42, 0.58), metal=0.0,
                   wear_col=(0.075, 0.030, 0.034), wear_rough=0.40, wear=0.5,
                   grime=0.5, peel=0.1, micro="fine"),
    "Bakelite": dict(base=(0.13, 0.028, 0.006), rough=(0.25, 0.40), metal=0.0,
                     wear_col=(0.20, 0.06, 0.015), wear_rough=0.35, wear=0.4,
                     grime=0.5, peel=0.1, micro="fine"),
    "AG4": dict(base=(0.227, 0.040, 0.0075), rough=(0.30, 0.46), metal=0.0,
                wear_col=(0.32, 0.10, 0.03), wear_rough=0.36, wear=0.4,
                grime=0.6, peel=0.1, micro="fine"),
    "AKNylon": dict(base=(0.007, 0.007, 0.007), rough=(0.58, 0.72), metal=0.0,
                    wear_col=(0.03, 0.03, 0.03), wear_rough=0.5, wear=0.5,
                    grime=0.5, peel=0.2, micro="stipple"),
    "AKBlued": dict(base=(0.045, 0.048, 0.056), rough=(0.34, 0.56), metal=0.35,
                    wear_col=(0.30, 0.30, 0.31), wear_rough=0.26, wear=1.0,
                    grime=0.6, peel=0.3, micro="mottle"),
    "AKWaffle": dict(base=(0.018, 0.018, 0.019), rough=(0.24, 0.38), metal=0.0,
                     wear_col=(0.45, 0.45, 0.47), wear_rough=0.30, wear=0.5,
                     grime=0.6, peel=0.4, micro="peel"),
    "AG4S": dict(base=(0.43, 0.11, 0.013), rough=(0.30, 0.46), metal=0.0,
                 wear_col=(0.70, 0.30, 0.05), wear_rough=0.36, wear=0.4,
                 grime=0.6, peel=0.1, micro="fine"),
    "SteelCase": dict(base=(0.16, 0.11, 0.045), rough=(0.25, 0.38), metal=0.6,
                      wear_col=(0.30, 0.26, 0.20), wear_rough=0.25, wear=0.2, grime=0.4,
                      peel=0.1),
    "CMagPolymer": dict(base=(0.03, 0.03, 0.032), rough=(0.50, 0.66), metal=0.0,
                        wear_col=(0.055, 0.055, 0.056), wear_rough=0.42, wear=0.5,
                        grime=0.6, peel=0.3, micro="stipple"),
    "P90Smoke": dict(base=(0.055, 0.042, 0.030), rough=(0.22, 0.36), metal=0.0,
                     wear_col=(0.10, 0.08, 0.06), wear_rough=0.45, wear=0.3,
                     grime=0.3, peel=0.1, micro="fine"),
    "AugOlive": dict(base=(0.127, 0.122, 0.085), rough=(0.58, 0.74), metal=0.0,
                     wear_col=(0.20, 0.19, 0.15), wear_rough=0.48, wear=0.4,
                     grime=0.5, peel=0.15, micro="stipple"),
    "AugPolymer": dict(base=(0.028, 0.028, 0.029), rough=(0.50, 0.66), metal=0.0,
                       wear_col=(0.06, 0.06, 0.06), wear_rough=0.42, wear=0.5,
                       grime=0.6, peel=0.3, micro="stipple"),
    "UMPPolymer": dict(base=(0.022, 0.0225, 0.024), rough=(0.50, 0.66), metal=0.0,
                       wear_col=(0.055, 0.055, 0.057), wear_rough=0.42, wear=0.5,
                       grime=0.6, peel=0.3, micro="stipple"),
    "G36Smoke": dict(base=(0.024, 0.0215, 0.019), rough=(0.30, 0.44), metal=0.0,
                     wear_col=(0.075, 0.068, 0.060), wear_rough=0.50, wear=0.4,
                     grime=0.3, peel=0.1, micro="fine"),
    "SVDSteel": dict(kit.FINISHES["MagSteel"], base=(0.017, 0.0174, 0.0185), rough=(0.38, 0.52)),
    "BoxGreen": dict(base=(0.052, 0.070, 0.050), rough=(0.54, 0.68), metal=0.0,
                     wear_col=(0.105, 0.130, 0.100), wear_rough=0.46, wear=0.4,
                     grime=0.5, peel=0.15, micro="stipple"),
    "LinkSteel": dict(base=(0.026, 0.026, 0.027), rough=(0.48, 0.60), metal=0.3,
                      wear_col=(0.16, 0.16, 0.165), wear_rough=0.36, wear=0.4,
                      grime=0.4, peel=0.2, micro="fine"),
    "BoxOlive": dict(base=(0.118, 0.124, 0.038), rough=(0.50, 0.64), metal=0.0,
                     wear_col=(0.34, 0.34, 0.29), wear_rough=0.40, wear=1.0,
                     grime=0.5, peel=0.2, micro="peel"),
    "Canvas": dict(base=(0.13, 0.11, 0.07), rough=(0.78, 0.92), metal=0.0,
                   wear_col=(0.20, 0.175, 0.12), wear_rough=0.85, wear=0.4,
                   grime=0.7, peel=0.1, micro="stipple"),
    "SG550Smoke": dict(base=(0.036, 0.0265, 0.0195), rough=(0.24, 0.36), metal=0.0,
                       wear_col=(0.095, 0.075, 0.058), wear_rough=0.48, wear=0.4,
                       grime=0.3, peel=0.1, micro="fine"),
    "GalilSteel": dict(kit.FINISHES["MagSteel"], base=(0.0215, 0.0218, 0.0225), rough=(0.42, 0.56)),
}
FINISHES["M14Steel"] = dict(kit.FINISHES["MagSteel"], base=(0.041, 0.0412, 0.0415), rough=(0.48, 0.62), metal=0.1)
FINISHES["VZ58Alloy"] = dict(kit.FINISHES["MagSteel"], base=(0.019, 0.0200, 0.0225), rough=(0.32, 0.45), wear_col=(0.12, 0.12, 0.125))
FINISHES["RPKEnamel"] = dict(FINISHES["AKEnamel"], base=(0.0180, 0.0183, 0.0195), rough=(0.40, 0.54), wear=0.55)
FINISHES["DrumEnamel"] = dict(FINISHES["RPKEnamel"])
FINISHES["VssPlastic"] = dict(base=(0.0185, 0.0132, 0.0113), rough=(0.42, 0.56), metal=0.0,
                              wear_col=(0.056, 0.043, 0.037), wear_rough=0.44, wear=0.55, grime=0.6, peel=0.15, micro="fine")
FINISHES["VssBlack"] = dict(FINISHES["VssPlastic"], base=(0.0155, 0.0157, 0.0165), wear_col=(0.052, 0.052, 0.053))
FINISHES["AKBlackPlastic"] = dict(base=(0.0230, 0.0231, 0.0242), rough=(0.50, 0.62), metal=0.0,
                                  wear_col=(0.060, 0.060, 0.062), wear_rough=0.44, wear=0.5, grime=0.5, peel=0.15, micro="stipple")
FINISHES[mac10_30.FINISH] = dict(kit.FINISHES["Blued"], base=(0.0270, 0.0272, 0.0305), rough=(0.38, 0.50), metal=0.45, wear_col=(0.26, 0.26, 0.265),
                                 wear_rough=0.32, wear=0.75, peel=0.1, micro="fine")
FINISHES[saiga12_8.FINISH] = dict(kit.FINISHES["Polymer"], base=(0.0255, 0.0255, 0.0268), rough=(0.52, 0.64), wear_col=(0.066, 0.066, 0.068), wear=0.5,
                                  peel=0.1, micro="fine")
FINISHES[saiga12_8.HULL] = dict(kit.FINISHES["Polymer"], base=(0.165, 0.0125, 0.0100), rough=(0.38, 0.52), wear_col=(0.28, 0.05, 0.04), wear=0.3, grime=0.3)
FINISHES[mp7_46x30.FINISH] = dict(base=(0.034, 0.034, 0.030), rough=(0.34, 0.48), metal=0.0, wear_col=(0.085, 0.085, 0.078), wear_rough=0.48, wear=0.4,
                                 grime=0.3, peel=0.1, micro="fine")
FINISHES[hk21_100.FINISH] = dict(kit.FINISHES["MagSteel"], base=(0.0100, 0.0100, 0.0102), rough=(0.34, 0.46), wear=0.6)
FINISHES[tec9_32.FINISH] = dict(kit.FINISHES["Blued"], base=(0.0260, 0.0274, 0.0284), rough=(0.40, 0.53), metal=0.3, wear_col=(0.25, 0.25, 0.255),
                                 wear_rough=0.33, wear=0.8, peel=0.12, micro="mottle")
FINISHES[m82_10.FINISH] = dict(kit.FINISHES["MagSteel"], base=(0.0175, 0.0176, 0.0184), rough=(0.38, 0.50), wear=0.7)
FINISHES[tmp_30.FINISH] = dict(kit.FINISHES["Polymer"], base=(0.0345, 0.0345, 0.0350), rough=(0.52, 0.64), wear_col=(0.125, 0.125, 0.126), wear=0.5, peel=0.1, micro="fine")
FINISHES[wa2000_6.FINISH] = dict(kit.FINISHES["MagSteel"], base=(0.0190, 0.0190, 0.0184), rough=(0.46, 0.58), wear=0.6, micro="mottle")
FINISHES[sr25_20.FINISH] = dict(kit.FINISHES["MagSteel"], base=(0.1260, 0.1262, 0.1290), rough=(0.50, 0.62), wear_col=(0.26, 0.26, 0.262), wear=0.5, peel=0.12, micro="mottle")
FINISHES[groza_20.FINISH] = dict(kit.FINISHES["MagSteel"], base=(0.0245, 0.0256, 0.0284), rough=(0.42, 0.55), wear_col=(0.36, 0.36, 0.365), wear=0.9)

LIPS = (0.020, 0.026)
FLOOR = (-0.138, -0.130)
IN_WELL = (-0.034, -0.028)
G3_LIPS = (0.041, 0.047)
G3_FLOOR = (-0.092, -0.084)
G3_IN_WELL = (-0.004, 0.002)
HK33_LIPS = (0.040, 0.046)
HK33_FLOOR = (-0.084, -0.076)
HK33_IN_WELL = (0.004, 0.024)
FAMAS_LIPS = (0.030, 0.036)
FAMAS_FLOOR = (-0.112, -0.100)
FAMAS_IN_WELL = (-0.018, 0.0)
UMP45_LIPS = (0.043, 0.050)
UMP45_FLOOR = (-0.189, -0.178)
UMP45_IN_WELL = (0.004, 0.024)
SVD_LIPS = (0.022, 0.027)
SVD_FLOOR = (-0.083, -0.072)
SVD_IN_WELL = (0.004, 0.012)
M14_LIPS = (0.041, 0.047)
M14_FLOOR = (-0.095, -0.086)
M14_IN_WELL = (0.004, 0.016)
GALIL_LIPS = (0.019, 0.024)
GALIL_FLOOR = (-0.180, -0.160)
GALIL_IN_WELL = (0.003, 0.016)
VZ58_LIPS = (0.015, 0.020)
VZ58_FLOOR = (-0.179, -0.171)
VZ58_IN_WELL = (0.002, 0.014)


def _rubbed(lips_at, floor_at, well_at):
    def extra(g, co, m, col, rough, wear):
        z = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs["Z"]
        lips = g.ramp(z, *lips_at)
        floor = g.math("SUBTRACT", 1.0, g.ramp(z, *floor_at))
        well = g.math("MULTIPLY", g.ramp(z, *well_at), 0.55)
        zone = g.math("MAXIMUM", kit.handled(g, 0.1),
                      g.math("MAXIMUM", g.math("MAXIMUM", lips, floor), well))
        wear = kit.zone_wear(g, co, m, wear, zone, 0.9)
        rough = g.mixf(g.math("MULTIPLY", lips, 0.5), rough, 0.34)
        return col, rough, wear, None
    return extra


def _enamel(g, co, m, col, rough, wear):
    col, rough, wear = ak_marks.zoned(col, rough, wear, g, co, m, ak762.MAGAZINE, crown=0.8)
    col, rough, wear = ak_marks.stamped(g, co, ak762.MAGAZINE, col, rough, wear)
    return col, rough, wear, None


def _pressed(magazine, crown=0.8):
    def extra(g, co, m, col, rough, wear):
        col, rough, wear = ak_marks.zoned(col, rough, wear, g, co, m, magazine, crown=crown)
        col, rough, wear = ak_marks.stamped(g, co, magazine, col, rough, wear)
        return col, rough, wear, None
    return extra


def _plum(g, co, m, col, rough, wear):
    colour, his = ak_marks.plum(g, co)
    col = g.mixc(0.85, col, colour)
    rough = g.mixf(0.7, rough, his)
    col, rough, wear = ak_marks.stamped(g, co, ak545.MAGAZINE, col, rough, wear)
    return col, rough, wear, None


def _ag4(g, co, m, col, rough, wear):
    colour, his = ak_marks.bakelite(g, co)
    col = g.mixc(0.85, col, colour)
    rough = g.mixf(0.6, rough, his)
    return col, rough, wear, None


INK = (0.30, 0.29, 0.26)


def _nylon(g, co, m, col, rough, wear):
    colour = ak_marks.tinted(g, ak_marks.polymer(g, co), (1.6, 1.6, 1.6))
    col = g.mixc(0.85, col, colour)
    col, rough, wear = ak_marks.stamped(g, co, ak545.BLACK_MAGAZINE, col, rough, wear)
    four = g.math("MULTIPLY", ak_marks.ink(g, co, "four", ak545.CALIBRE.half), 0.8)
    col = g.mixc(four, col, INK)
    return col, rough, wear, None


YELLOWER = (1.9, 2.75, 1.75)


def _ag4s(g, co, m, col, rough, wear):
    colour, his = ak_marks.bakelite(g, co)
    col = g.mixc(0.85, col, ak_marks.tinted(g, colour, YELLOWER))
    rough = g.mixf(0.6, rough, his)
    return col, rough, wear, None


def _ak_steel(g, co, m, col, rough, wear):
    col, rough, wear = ak_marks.zoned(col, rough, wear, g, co, m)
    return col, rough, wear, None


def _drum(g, co, m, col, rough, wear):
    # its ribs are too round to wear like edges
    col, rough, wear = ak_marks.zoned(col, rough, wear, g, co, m)
    return col, rough, g.math("MULTIPLY", wear, 0.25), None


EXTRAS = {"MagAlu": _rubbed(LIPS, FLOOR, IN_WELL),
          "MagSteel": _rubbed(G3_LIPS, G3_FLOOR, G3_IN_WELL),
          "HK33Steel": _rubbed(HK33_LIPS, HK33_FLOOR, HK33_IN_WELL),
          "FAMASAlloy": _rubbed(FAMAS_LIPS, FAMAS_FLOOR, FAMAS_IN_WELL),
          "UMPPolymer": _rubbed(UMP45_LIPS, UMP45_FLOOR, UMP45_IN_WELL),
          "SVDSteel": _rubbed(SVD_LIPS, SVD_FLOOR, SVD_IN_WELL),
          "GalilSteel": _rubbed(GALIL_LIPS, GALIL_FLOOR, GALIL_IN_WELL),
          "AKEnamel": _enamel, "AKPlum": _plum, "AKSteel": _ak_steel, "AG4": _ag4,
          "AKNylon": _nylon, "AKBlued": _pressed(ak762.SLAB_MAGAZINE),
          "AKWaffle": _pressed(ak762.WAFFLE_MAGAZINE, crown=0.3), "AG4S": _ag4s}
EXTRAS["RPKEnamel"] = _pressed(ak762_rpk.MAGAZINE, crown=0.4)
EXTRAS["DrumEnamel"] = _drum
EXTRAS["AKBlackPlastic"] = ak762_plastic.paint
EXTRAS[mac10_30.FINISH] = mac10_30.paint
EXTRAS[saiga12_8.FINISH] = saiga12_8.paint
EXTRAS[mp7_46x30.FINISH] = mp7_46x30.paint
EXTRAS[hk21_100.FINISH] = hk21_100.paint
EXTRAS[tec9_32.FINISH] = tec9_32.paint
EXTRAS[m82_10.FINISH] = m82_10.paint
EXTRAS[tmp_30.FINISH] = tmp_30.paint
EXTRAS[wa2000_6.FINISH] = wa2000_6.paint
EXTRAS[sr25_20.FINISH] = sr25_20.paint
EXTRAS[groza_20.FINISH] = groza_20.paint
EXTRAS["M14Steel"] = _rubbed(M14_LIPS, M14_FLOOR, M14_IN_WELL)
EXTRAS["VZ58Alloy"] = _rubbed(VZ58_LIPS, VZ58_FLOOR, VZ58_IN_WELL)
HEIGHTS = {"AKEnamel": lambda g, co: ak_marks.stamped_height(g, co, ak762.MAGAZINE),
           "AKPlum": lambda g, co: ak_marks.stamped_height(g, co, ak545.MAGAZINE),
           "AKBlued": lambda g, co: ak_marks.stamped_height(g, co, ak762.SLAB_MAGAZINE),
           "AKWaffle": lambda g, co: ak_marks.stamped_height(g, co, ak762.WAFFLE_MAGAZINE)}
HEIGHTS["AKBlackPlastic"] = ak762_plastic.height
HEIGHTS[saiga12_8.FINISH] = saiga12_8.height
HEIGHTS[mp7_46x30.FINISH] = mp7_46x30.height
HEIGHTS[tmp_30.FINISH] = tmp_30.height

PROPERTIES = {"STANAG_Mag30": {"rub": 0.5}, "STANAGW_Mag30": {"rub": 0.5},
              "CMAG_Mag100": {"rub": 0.7}, "G3_Mag20": {"rub": 0.6}, "HK33_Mag25": {"rub": 0.6},
              "FAMAS_Mag25": {"rub": 0.6},
              "P90MAG_Mag50": {"rub": 0.4}, "FAL20_Mag20": {"rub": 0.6},
              "AK762_Mag30": {"rub": 0.8}, "AK545_Mag30": {"rub": 0.6},
              "AUG30_Body": {"rub": 0.5}, "AUG30_Plate": {"rub": 0.7},
              "AK762AG4_Mag30": {"rub": 0.6}, "AK545BLK_Mag30": {"rub": 0.6},
              "AK762SLAB_Mag30": {"rub": 0.8}, "AK762WAF_Mag30": {"rub": 0.8},
              "AK545BAK_Mag30": {"rub": 0.6}, "UMP45_Mag25": {"rub": 0.6},
              "G36MAG_Mag30": {"rub": 0.6}, "G36MAG_Fittings": {"rub": 0.5},
              "SVDMAG_Mag10": {"rub": 0.6},
              "M249BOX_Box200": {"rub": 0.5}, "M249BOX_Belt": {"rub": 0.4},
              "SG550MAG_Mag30": {"rub": 0.6}, "SG550MAG_Fittings": {"rub": 0.5}}
PROPERTIES.update({"PKMBOX_Box100": {"rub": 1.0}, "PKMBOX_Lid": {"rub": 1.0}, "PKMBOX_Flap": {"rub": 1.0},
                   "PKMBOX_Strap": {"rub": 0.6}, "PKMBOX_Belt": {"rub": 0.4}})
PROPERTIES["GALILMAG_Mag35"] = {"rub": 0.7}
PROPERTIES["M14MAG_Mag20"] = {"rub": 0.7}
PROPERTIES["VZ58MAG_Mag30"] = {"rub": 0.35}
PROPERTIES["VSSMAG20_Mag20"] = {"rub": 0.7}
PROPERTIES["VSSMAG10_Mag10"] = {"rub": 0.6}
PROPERTIES[ak762_plastic.PREFIX + "_Mag30"] = {"rub": 0.6}
PROPERTIES.update({"AK762RPK_Mag40": {"rub": 0.45}, "AK762DRUM_Mag75": {"rub": 0.35}})
PROPERTIES.update({mp7_46x30.MAG40.body: {"rub": 0.5, "marks": 1.0}, mp7_46x30.MAG20.body: {"rub": 0.5}})
PROPERTIES.update({"HK21BOX_Box100": {"rub": 0.8}, "HK21BOX_Belt": {"rub": 0.4}, "HK21BOX_LooseBelt": {"rub": 0.4}})
PROPERTIES["M82MAG_Mag10"] = {"rub": 0.7}
PROPERTIES[wa2000_6.PREFIX + "_Mag6"] = {"rub": 0.6}
PROPERTIES[groza_20.PREFIX + "_Mag20"] = {"rub": 0.7}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def images():
    return ak_marks.images() + [saiga12_8.decal().name] + mp7_46x30.images() + tmp_30.images()


def material(finish):
    return PREFIX + "_" + finish


def set_properties():
    import bpy
    for name, props in PROPERTIES.items():
        ob = bpy.data.objects.get(name)
        if ob is not None:
            for k, v in props.items():
                ob[k] = v
