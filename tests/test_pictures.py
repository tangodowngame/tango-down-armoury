import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
LISTS = sorted(path for top in ("weapons", "equipment", "armour") for path in (ROOT / top).glob("**/pictures*.json"))
STATE = {"name", "show", "hide", "move", "dir", "zoom"}


class PictureListsTest(unittest.TestCase):
    def test_lists_are_beside_a_build_and_named_for_one_item(self):
        self.assertTrue(LISTS)
        ids = [re.fullmatch(r"pictures_([a-z0-9_]+)\.json", path.name) for path in LISTS]
        for path, found in zip(LISTS, ids):
            with self.subTest(path.name):
                self.assertTrue(found)
                self.assertTrue((path.parent / "build.py").exists())
        self.assertEqual(len(ids), len({found[1] for found in ids if found}))

    def test_entries_have_known_fields_and_unique_names(self):
        for path in LISTS:
            with self.subTest(path.name):
                lists = json.loads(path.read_text())
                self.assertLessEqual(set(lists), {"states", "closeups"})
                for kind, fields in (("states", STATE), ("closeups", STATE | {"objects"})):
                    names = [entry["name"] for entry in lists.get(kind, [])]
                    self.assertEqual(len(names), len(set(names)))
                    for entry in lists.get(kind, []):
                        self.assertRegex(entry["name"], r"^[a-z0-9_]+$")
                        self.assertLessEqual(set(entry), fields)
                        self.assertLessEqual({key for move in entry.get("move", {}).values() for key in move},
                                             {"turn", "slide_mm"})
                self.assertTrue(all(close["objects"] for close in lists.get("closeups", [])))


if __name__ == "__main__":
    unittest.main()
