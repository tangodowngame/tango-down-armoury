from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]
OPTIONS = {
    "Muzzle_KAC_QD": {"hides": ["M4_FlashHider"]},
    "Torch_Clamp": {"hides": []},
    "Sight_M68": {"hides": []},
}
LAUNCHER = {
    "Launcher_M203": {"hides": ["M4_HandguardBottom"],
                      "brings": {"M4A1": ("Launcher_M203_M4",), "M16A2": ("Launcher_M203_M16",)},
                      "hides_on": {"M16A2": ("M4_HandguardTop",)}},
}


class M16VariantsTest(unittest.TestCase):
    def setUp(self):
        self.v = runpy.run_path(str(ROOT / "weapons/rifles/m16_family/m4/variants.py"))

    def test_the_default_is_the_m4_as_built(self):
        self.assertEqual(self.v["DEFAULT"], "M4A1")
        self.assertEqual(self.v["dropped"]("M4A1"), ())
        self.assertEqual(self.v["VARIANTS"]["M4A1"]["muzzle_shift"], 0.0)

    def test_the_suppressor_hides_the_flash_hider_of_the_variant_shown(self):
        hidden = self.v["hidden"]
        self.assertEqual(hidden(OPTIONS, {"Muzzle_KAC_QD"}, "M4A1"), {"M4_FlashHider"})
        self.assertIn("M16_FlashHider", hidden(OPTIONS, {"Muzzle_KAC_QD"}, "M16A4"))
        self.assertNotIn("M16_FlashHider", hidden(OPTIONS, set(), "M16A4"))

    def test_the_m16_always_hides_the_m4_parts_it_replaces(self):
        self.assertLessEqual(set(self.v["dropped"]("M16A4")),
                             self.v["hidden"](OPTIONS, set(), "M16A4"))

    def test_everything_either_variant_hides_is_switched_back(self):
        switched = self.v["switched"](OPTIONS)
        for variant in self.v["VARIANTS"]:
            self.assertLessEqual(self.v["hidden"](OPTIONS, set(OPTIONS), variant), switched)

    def test_a_part_with_no_stand_in_is_left_out(self):
        self.assertEqual(self.v["swap"](("M4_Barrel", "M4_ReceiverExtension", "M4_Upper"), "M16A4"),
                         ("M16_Barrel", "M4_Upper"))

    def test_only_the_m4_offers_the_torch_clamp(self):
        self.assertIn("Torch_Clamp", self.v["offered"](OPTIONS, "M4A1"))
        self.assertEqual(self.v["offered"](OPTIONS, "M16A4"), ("Muzzle_KAC_QD", "Sight_M68"))

    def test_the_launcher_brings_the_fitting_of_the_rifle_it_is_on(self):
        brought = self.v["brought"]
        self.assertEqual(brought(LAUNCHER, {"Launcher_M203"}, "M4A1"), ("Launcher_M203_M4",))
        self.assertEqual(brought(LAUNCHER, {"Launcher_M203"}, "M16A2"), ("Launcher_M203_M16",))
        self.assertEqual(brought(LAUNCHER, set(), "M4A1"), ())

    def test_the_launcher_hides_the_top_handguard_on_the_m16_only(self):
        hidden = self.v["hidden"]
        self.assertEqual(hidden(LAUNCHER, {"Launcher_M203"}, "M4A1"), {"M4_HandguardBottom"})
        self.assertIn("M16_HandguardTop", hidden(LAUNCHER, {"Launcher_M203"}, "M16A2"))

    def test_the_model_733_does_not_offer_the_launcher(self):
        self.assertEqual(self.v["offered"](LAUNCHER, "M733"), ())
        self.assertEqual(self.v["offered"](LAUNCHER, "M4A1"), ("Launcher_M203",))


if __name__ == "__main__":
    unittest.main()
