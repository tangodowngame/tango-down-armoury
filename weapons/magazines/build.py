import json
import os
import sys

import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path[:0] = [HERE, os.path.join(REPO, "lib")]

from magazines import (ak545, ak762, aug30, cmag556, fal20, famas_25, g3_20, g36_30, hk33_25,
                       m249_200, p90_50, sg550_30, stanag, stanag_window, svd_10, ump45_25)
from magazines import ak_options, shading, texture
from magazines import pkm_100
from magazines import galil_35
from magazines import m14_20
from magazines import vz58_30
from magazines import ak762_rpk
from magazines import vss_9x39
from magazines import ak762_plastic
from magazines import mac10_30
from magazines import saiga12_8
from magazines import mp7_46x30
from magazines import hk21_100
from magazines import tec9_32
from magazines import m82_10
from magazines import tmp_30
from magazines import wa2000_6
from magazines import sr25_20
from magazines import groza_20
from weapon_kit import bake, scene, uv
from weapon_kit.texsets import TextureSets

mat = shading.material
MAGAZINES = {
    "STANAG30": ("STANAG", stanag.COLLECTION,
                 lambda m: stanag.place(m, mat("MagAlu"), mat("Follower"), mat("Brass"),
                                        mat("Copper"))),
    "STANAG30Window": ("STANAGW", stanag_window.COLLECTION,
                       lambda m: stanag_window.place(m, mat("MagAlu"), mat("Follower"),
                                                     mat("Brass"), mat("Copper"))),
    "CMag100": ("CMAG", cmag556.COLLECTION,
                lambda m: cmag556.place(m, mat("CMagPolymer"), mat("Brass"), mat("Copper"))),
    "G3Mag20": ("G3", g3_20.COLLECTION,
                lambda m: g3_20.place(g3_20.COLLECTION, m.to_translation(), 0.0, mat("MagSteel"),
                                      mat("Brass"), mat("Copper"))),
    "HK33Mag25": ("HK33", hk33_25.COLLECTION,
                  lambda m: hk33_25.place(hk33_25.COLLECTION, m.to_translation(),
                                          mat("HK33Steel"), mat("Brass"), mat("Copper"))),
    "P90Mag50": ("P90MAG", p90_50.COLLECTION,
                 lambda m: p90_50.place(m, mat("P90Smoke"), mat("Brass"), mat("Copper"))),
    "FAL20": ("FAL20", fal20.COLLECTION,
              lambda m: fal20.place(m, mat("MagSteel"), mat("Follower"), mat("Brass"),
                                    mat("Copper"))),
    "AK762Mag30": ("AK762", ak762.COLLECTION,
                   lambda m: ak762.place(m, mat("AKEnamel"), mat("SteelCase"), mat("Copper"))),
    "AK545Mag30": ("AK545", ak545.COLLECTION,
                   lambda m: ak545.place(m, mat("AKPlum"), mat("AKSteel"), mat("SteelCase"),
                                         mat("Copper"))),
    "AUG30": ("AUG30", aug30.COLLECTION, lambda m: aug30.place(m.to_translation())),
    "UMP45Mag25": ("UMP45", ump45_25.COLLECTION,
                   lambda m: ump45_25.place(ump45_25.COLLECTION, m.to_translation(), 0.0,
                                            mat("UMPPolymer"), mat("Brass"), mat("Copper"))),
}
PAINT = {"AUG30": lambda ts, obs: aug30.paint_rounds(ts.image("AUG30", "bc"), obs[0])}
MAGAZINES.update({o.set_name: (o.prefix, o.collection, lambda m, o=o: o.place(m, mat))
                  for o in ak_options.OPTIONS})
MAGAZINES["FAMASMag25"] = ("FAMAS", famas_25.COLLECTION,
                           lambda m: famas_25.place(famas_25.COLLECTION, m.to_translation(),
                                                    mat("FAMASAlloy"), mat("Brass"), mat("Copper")))
MAGAZINES["G36Mag30"] = ("G36MAG", g36_30.COLLECTION,
                         lambda m: g36_30.place(g36_30.COLLECTION, m.to_translation(),
                                                mat("G36Smoke"), mat("UMPPolymer"), mat("Brass"),
                                                mat("Copper")))
MAGAZINES["SVDMag10"] = ("SVDMAG", svd_10.COLLECTION,
                         lambda m: svd_10.place(svd_10.COLLECTION, m.to_translation(),
                                                mat("SVDSteel"), mat("Brass"), mat("Copper")))
MAGAZINES["M249Box200"] = ("M249BOX", m249_200.COLLECTION,
                           lambda m: m249_200.place(m249_200.COLLECTION, m.to_translation(),
                                                    mat("BoxGreen"), mat("LinkSteel"), mat("Brass"),
                                                    mat("Copper")))
MAGAZINES["PKMBox100"] = ("PKMBOX", pkm_100.COLLECTION,
                          lambda m: pkm_100.place(pkm_100.COLLECTION, m.to_translation(),
                                                  mat("BoxOlive"), mat("Canvas"), mat("LinkSteel"),
                                                  mat("Brass"), mat("Copper")))
MAGAZINES["SG550Mag30"] = ("SG550MAG", sg550_30.COLLECTION,
                           lambda m: sg550_30.place(sg550_30.COLLECTION, m.to_translation(),
                                                    mat("SG550Smoke"), mat("UMPPolymer"),
                                                    mat("Brass"), mat("Copper")))
MAGAZINES["GalilMag35"] = ("GALILMAG", galil_35.COLLECTION,
                           lambda m: galil_35.place(galil_35.COLLECTION, m.to_translation(),
                                                    mat("GalilSteel"), mat("Brass"), mat("Copper")))
MAGAZINES["M14Mag20"] = ("M14MAG", m14_20.COLLECTION,
                         lambda m: m14_20.place(m14_20.COLLECTION, m.to_translation(),
                                                mat("M14Steel"), mat("Brass"), mat("Copper")))
MAGAZINES["VZ58Mag30"] = ("VZ58MAG", vz58_30.COLLECTION,
                          lambda m: vz58_30.place(vz58_30.COLLECTION, m.to_translation(),
                                                  mat("VZ58Alloy"), mat("SteelCase"), mat("Copper")))
MAGAZINES["AK762Mag40"] = ("AK762RPK", ak762_rpk.BOX,
                           lambda m: ak762_rpk.place(m, mat("RPKEnamel"), mat("SteelCase"), mat("Copper")))
MAGAZINES["AK762Drum75"] = ("AK762DRUM", ak762_rpk.DRUM,
                            lambda m: ak762_rpk.place_drum(m, mat("DrumEnamel"), mat("SteelCase"), mat("Copper")))
MAGAZINES["Vss939Mag20"] = ("VSSMAG20", vss_9x39.MAG20.collection,
                            lambda m: vss_9x39.MAG20.place(vss_9x39.MAG20.collection, m.to_translation(), mat))
MAGAZINES["Vss939Mag10"] = ("VSSMAG10", vss_9x39.MAG10.collection,
                            lambda m: vss_9x39.MAG10.place(vss_9x39.MAG10.collection, m.to_translation(), mat))
MAGAZINES[ak762_plastic.SET] = (ak762_plastic.PREFIX, ak762_plastic.COLLECTION, lambda m: ak762_plastic.place(m, mat))
MAGAZINES[mac10_30.SET] = (mac10_30.PREFIX, mac10_30.COLLECTION, lambda m: mac10_30.place(m, mat))
MAGAZINES[saiga12_8.SET] = (saiga12_8.PREFIX, saiga12_8.COLLECTION, lambda m: saiga12_8.place(m, mat))
MAGAZINES.update({o.set: (o.prefix, o.collection, lambda m, o=o: o.place(m, mat)) for o in mp7_46x30.MAGAZINES})
MAGAZINES[hk21_100.SET] = (hk21_100.PREFIX, hk21_100.COLLECTION, lambda m: hk21_100.place(m, mat))
MAGAZINES[tec9_32.SET] = (tec9_32.PREFIX, tec9_32.COLLECTION, lambda m: tec9_32.place(m, mat))
MAGAZINES[m82_10.SET] = (m82_10.PREFIX, m82_10.COLLECTION, lambda m: m82_10.place(m, mat))
MAGAZINES[tmp_30.SET] = (tmp_30.PREFIX, tmp_30.COLLECTION, lambda m: tmp_30.place(m, mat))
MAGAZINES[wa2000_6.SET] = (wa2000_6.PREFIX, wa2000_6.COLLECTION, lambda m: wa2000_6.place(m, mat))
MAGAZINES[sr25_20.SET] = (sr25_20.PREFIX, sr25_20.COLLECTION, lambda m: sr25_20.place(m, mat))
MAGAZINES[groza_20.SET] = (groza_20.PREFIX, groza_20.COLLECTION, lambda m: groza_20.place(m, mat))
SPACING = 0.30
CEILING = 3277


def textures():
    sets = {name: texture.objects(name, prefix) for name, (prefix, _, _) in MAGAZINES.items()}
    return TextureSets(texture.PREFIX, texture.FOLDER, sets)


def build():
    scene.reset("magazines", [c for _, c, _ in MAGAZINES.values()] + [scene.CUTTERS],
                shading.sources)
    for i, (_, _, place) in enumerate(MAGAZINES.values()):
        place(Matrix.Translation((SPACING * i, 0.0, 0.0)))
    shading.set_properties()
    bpy.context.view_layer.update()


def run(names):
    ts = textures()
    build()
    state = uv.shown_all()
    uv.apply_stacks([ob for ob in bpy.data.objects
                     if ob.type == "MESH" and not ob.name.startswith(scene.CUT_PREFIX)])
    sets = {name: [bpy.data.objects[n] for n in ts.sets[name]] for name in ts.sets}
    texel = {}
    for name in names:
        texel.update(uv.unwrap_sets({name: sets[name]}, ceiling=CEILING))
        bake.bake_all(ts, {name: sets[name]})
        if name in PAINT:
            PAINT[name](ts, sets[name])
        texture.save_uvs(name, sets[name])
    uv.put_back(state)
    return ts, sets, texel


def preview(out):
    ts = textures()
    build()
    state = uv.shown_all()
    uv.apply_stacks([ob for ob in bpy.data.objects
                     if ob.type == "MESH" and not ob.name.startswith(scene.CUT_PREFIX)])
    sets = {name: [bpy.data.objects[n] for n in ts.sets[name]] for name in ts.sets}
    for name, obs in sets.items():
        texture.loader(name)(obs)
    bake.apply_materials(ts, sets, shading.names(), shading.images())
    p90_50.translucent(bpy.data.objects["P90MAG_Mag50"])
    g36_30.translucent(bpy.data.objects["G36MAG_Mag30"])
    sg550_30.translucent(bpy.data.objects["SG550MAG_Mag30"])
    for magazine in mp7_46x30.MAGAZINES:
        magazine.translucent()
    uv.put_back(state)
    bpy.context.view_layer.update()
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.parent is not None
               and o.parent.type == "EMPTY"]:
        i = round(ob.matrix_world.translation.x / SPACING)
        shift = (-SPACING * i, -0.22 * (i % 4), -0.34 * (i // 4))
        ob.location = tuple(ob.location[k] + shift[k] for k in range(3))
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--preview" in argv:
        preview(argv[argv.index("--preview") + 1])
        return
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    names = list(MAGAZINES) if "--all" in argv else [a for a in argv if a in MAGAZINES]
    unknown = [a for a in argv if not a.startswith("--") and a != out and a not in MAGAZINES]
    if unknown:
        raise SystemExit("magazines/build.py: no magazine set %s (sets: %s)"
                         % (unknown, ", ".join(MAGAZINES)))
    if not names:
        raise SystemExit("magazines/build.py: name the sets to bake, or --all to bake every one "
                         "over its tracked textures (sets: %s)" % ", ".join(MAGAZINES))
    ts, sets, texel = run(names)
    print("MAGAZINES BAKED", json.dumps(texel))
    if out:
        baked = {n: sets[n] for n in names}
        bake.apply_materials(ts, baked, shading.names(), shading.images())
        if "P90Mag50" in baked:
            p90_50.translucent(bpy.data.objects["P90MAG_Mag50"])
        if "G36Mag30" in baked:
            g36_30.translucent(bpy.data.objects["G36MAG_Mag30"])
        if "SG550Mag30" in baked:
            sg550_30.translucent(bpy.data.objects["SG550MAG_Mag30"])
        for magazine in mp7_46x30.MAGAZINES:
            if magazine.set in baked:
                magazine.translucent()
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, copy=True)


main()
