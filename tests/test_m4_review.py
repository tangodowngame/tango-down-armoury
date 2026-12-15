from pathlib import Path
import runpy
import unittest


ROOT = Path(__file__).resolve().parents[1]


class M4ReviewTest(unittest.TestCase):
    def test_inferred_values_name_the_current_build_script(self):
        module = runpy.run_path(str(ROOT / "weapons/rifles/m16_family/m4/inferred.py"))
        markdown = module["markdown"]()
        self.assertIn("weapons/rifles/m16_family/build.py --review", markdown)
        self.assertNotIn("weapons/rifles/colt_m4a1", markdown)


if __name__ == "__main__":
    unittest.main()
