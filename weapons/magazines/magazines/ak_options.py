from . import ak545, ak762


class Option:
    def __init__(self, set_name, prefix, collection, gun, magazine, finishes, label, part):
        self.set_name = set_name
        self.part = part
        self.prefix = prefix
        self.collection = collection
        self.gun = gun
        self.magazine = magazine
        self.finishes = finishes
        self.label = label

    def objects(self):
        return (self.prefix + "_Mag30", self.prefix + "_Rounds")

    def place(self, matrix, material):
        return self.magazine.place(matrix, [material(f) for f in self.finishes],
                                   material("SteelCase"), material("Copper"), self.collection,
                                   self.prefix)


OPTIONS = [
    Option("AK762AG4Mag30", "AK762AG4", "Mag_AK762_AG4", "AKM", ak762.AG4_MAGAZINE,
           ("AG4", "AKSteel"), "7.62 AG4 bakelite", "ak762_ag4"),
    Option("AK545BlackMag30", "AK545BLK", "Mag_AK545_Black", "AK74", ak545.BLACK_MAGAZINE,
           ("AKNylon", "AKSteel"), "5.45 gen 4 black", "ak545_black"),
    Option("AK762SlabMag30", "AK762SLAB", "Mag_AK762_Slab", "AKM", ak762.SLAB_MAGAZINE,
           ("AKBlued",), "7.62 slab-side", "ak762_slab"),
    Option("AK762WaffleMag30", "AK762WAF", "Mag_AK762_Waffle", "AKM", ak762.WAFFLE_MAGAZINE,
           ("AKWaffle",), "7.62 aluminium waffle", "ak762_waffle"),
    Option("AK545BakeliteMag30", "AK545BAK", "Mag_AK545_Bakelite", "AK74",
           ak545.GEN1_MAGAZINE, ("AG4S", "AKSteel"), "5.45 gen 1 bakelite", "ak545_bakelite"),
]
BY_SET = {o.set_name: o for o in OPTIONS}
