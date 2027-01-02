import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
README = (ROOT / "README.md").read_text()
SHARED = {"weapons/magazines", "weapons/attachments"}


def rows():
    """The README's gun table as {folder: the options cells of its rows, joined}."""
    table = README.split("\n## Guns\n", 1)[1].split("\n## ", 1)[0]
    found = {}
    for line in table.splitlines():
        link = re.search(r"\]\((weapons/[a-z]+/[a-z0-9_]+)\)", line)
        if link:
            found[link[1]] = found.get(link[1], "") + line.rsplit("|", 2)[1]
    return found


def built():
    listed = (ROOT / "tools/build_all.sh").read_text().split("WEAPONS=", 1)[1].split("\nEOF", 1)[0]
    return set(re.findall(r"\|(weapons/[^|]+)\|", listed)) - SHARED


class GunListTest(unittest.TestCase):
    def test_every_gun_that_is_built_is_listed(self):
        self.assertEqual(set(rows()), built())

    def test_every_option_listed_is_a_collection_of_that_gun(self):
        for folder, options in rows().items():
            pictures = [json.loads(p.read_text()) for p in (ROOT / folder).glob("pictures_*.json")]
            shown = {name for p in pictures for state in p["states"] for name in state.get("show", [])}
            for name in re.findall(r"`([A-Z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)*)`", options):
                with self.subTest(folder, option=name):
                    self.assertIn(name, shown)


if __name__ == "__main__":
    unittest.main()
