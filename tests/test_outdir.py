import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lib"))

import outdir  # noqa: E402


class OutputDirectoryTest(unittest.TestCase):
    def setUp(self):
        self.repo = tempfile.TemporaryDirectory()
        self.addCleanup(self.repo.cleanup)
        self.root = self.repo.name

    def config(self, text):
        Path(self.root, outdir.CONFIG_NAME).write_text(text)

    def resolve(self, env=None, argv=()):
        return outdir.settings(env=env or {}, argv=list(argv), root=self.root)

    def test_default_is_the_repository_out_folder(self):
        self.assertEqual(self.resolve(), (os.path.join(self.root, "out"), "armoury"))

    def test_default_paths_are_the_ones_the_scripts_used_before(self):
        kw = dict(env={}, argv=[], root=self.root)
        out = os.path.join(self.root, "out")
        self.assertEqual(outdir.masters_dir(**kw), os.path.join(out, "masters"))
        self.assertEqual(outdir.equipment_dir(**kw), os.path.join(out, "equipment"))
        self.assertEqual(outdir.armour_dir(**kw), os.path.join(out, "armour"))
        self.assertEqual(outdir.textures("/own/textures", "akm", **kw), "/own/textures")

    def test_local_config_replaces_the_default(self):
        self.config('out = "/somewhere"\nlayout = "tango-down-assets"\n')
        self.assertEqual(self.resolve(), ("/somewhere", "tango-down-assets"))

    def test_relative_config_path_is_from_the_repository_root(self):
        self.config('out = "../assets"\n')
        self.assertEqual(self.resolve()[0], os.path.normpath(os.path.join(self.root, "..", "assets")))

    def test_environment_beats_the_config(self):
        self.config('out = "/from-config"\n')
        self.assertEqual(self.resolve(env={"ARMOURY_OUT": "/from-env"})[0], "/from-env")

    def test_command_line_beats_the_environment(self):
        argv = ["blender", "--python", "x.py", "--", "--out-dir", "/from-flag"]
        self.assertEqual(self.resolve(env={"ARMOURY_OUT": "/from-env"}, argv=argv)[0], "/from-flag")

    def test_flag_before_the_double_dash_is_not_ours(self):
        argv = ["blender", "--out-dir", "/not-ours", "--", "--bake"]
        self.assertEqual(self.resolve(argv=argv)[0], os.path.join(self.root, "out"))

    def test_assets_layout_follows_the_asset_repository(self):
        kw = dict(env={"ARMOURY_OUT": "/a", "ARMOURY_LAYOUT": "tango-down-assets"}, argv=[],
                  root=self.root)
        self.assertEqual(outdir.master("akm_master.blend", **kw), "/a/weapons/akm_master.blend")
        self.assertEqual(outdir.equipment_dir(**kw), "/a/equipment/kit")
        self.assertEqual(outdir.armour_dir(**kw), "/a/equipment/armour")
        self.assertEqual(outdir.textures("/own", "akm", **kw), "/a/weapons/textures/akm")

    def test_unknown_layout_is_refused(self):
        with self.assertRaises(SystemExit):
            self.resolve(env={"ARMOURY_LAYOUT": "nonsense"})

    def test_command_prints_what_build_all_needs(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "lib/outdir.py"), "masters"],
            env=dict(os.environ, ARMOURY_OUT="/a", ARMOURY_LAYOUT="tango-down-assets"),
            cwd=self.root, text=True, capture_output=True, check=True)
        self.assertEqual(result.stdout.strip(), "/a/weapons")


if __name__ == "__main__":
    unittest.main()
