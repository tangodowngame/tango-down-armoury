from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]


class SmokeColoursTest(unittest.TestCase):
    def setUp(self):
        self.c = runpy.run_path(str(ROOT / "weapons/grenades/smoke_nato/colours.py"))

    def test_the_default_is_the_violet_grenade_under_its_old_name(self):
        self.assertEqual(self.c["DEFAULT"], "violet")
        self.assertEqual(self.c["asset_name"]("violet"), "smoke_nato")
        self.assertEqual(self.c["COLOURS"]["violet"],
                         dict(can="#4a5230", lid="#7a3fa6", ink="#8744b8", words=("SMOKE", "VIOLET")))

    def test_every_other_colour_has_a_name_of_its_own(self):
        names = [self.c["asset_name"](colour) for colour in self.c["COLOURS"]]
        self.assertEqual(names, ["smoke_nato", "smoke_nato_red", "smoke_nato_green", "smoke_nato_yellow",
                                 "smoke_nato_white"])

    def test_the_coloured_ones_share_the_olive_can_and_name_their_colour(self):
        for colour in ("red", "green", "yellow"):
            look = self.c["COLOURS"][colour]
            self.assertEqual(look["can"], self.c["COLOURS"]["violet"]["can"])
            self.assertEqual(look["words"], ("SMOKE", colour.upper()))

    def test_the_white_one_is_the_hc_grenade_in_another_can(self):
        white = self.c["COLOURS"]["white"]
        self.assertNotEqual(white["can"], self.c["COLOURS"]["violet"]["can"])
        self.assertEqual(white["words"], ("SMOKE", "WHITE", "HC"))


if __name__ == "__main__":
    unittest.main()
