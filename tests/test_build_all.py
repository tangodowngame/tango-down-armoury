import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BuildAllPathsTest(unittest.TestCase):
    def run_build(self, *selection):
        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            (repo / "tools").mkdir()
            shutil.copy(ROOT / "tools/build_all.sh", repo / "tools/build_all.sh")
            (repo / "tools/screenshot.py").symlink_to(ROOT / "tools/screenshot.py")
            for directory in ("weapons", "equipment", "armour", "lib"):
                (repo / directory).symlink_to(ROOT / directory, target_is_directory=True)

            calls = repo / "calls.jsonl"
            blender = repo / "fake-blender"
            blender.write_text(
                "#!/usr/bin/env python3\n"
                "import json, os, pathlib, sys\n"
                "args = sys.argv[1:]\n"
                "script = args[args.index('--python') + 1]\n"
                "with open(os.environ['BLENDER_CALLS'], 'a') as log:\n"
                "    log.write(json.dumps(args) + '\\n')\n"
                "if not pathlib.Path(script).is_file():\n"
                "    print('missing Blender script: ' + script, file=sys.stderr)\n"
                "    sys.exit(1)\n"
            )
            blender.chmod(0o755)
            env = dict(os.environ, BLENDER=str(blender), BLENDER_CALLS=str(calls))
            result = subprocess.run(
                ["bash", str(repo / "tools/build_all.sh"), *selection],
                cwd=repo, env=env, text=True, capture_output=True, check=False,
            )
            logs = "\n".join(
                path.read_text() for path in (repo / "out/logs").glob("*.log")
            )
            commands = [json.loads(line) for line in calls.read_text().splitlines()]
            return result, logs, commands

    def test_all_build_entries_refer_to_existing_scripts(self):
        result, logs, commands = self.run_build()
        self.assertEqual(result.returncode, 0, result.stdout + logs)
        scripts = [command[command.index("--python") + 1] for command in commands]
        self.assertIn("weapons/rifles/m16_family/build.py", scripts)
        for name in ("frag_nato", "frag_warsaw", "flashbang", "smoke_nato"):
            self.assertIn(f"weapons/grenades/{name}/build.py", scripts)
        self.assertIn("armour/helmets/pasgt/build.py", scripts)
        self.assertEqual(scripts.count("tools/screenshot.py"), len(scripts) // 2)

    def test_selected_assets_keep_the_existing_selector_and_bake_flags(self):
        result, logs, commands = self.run_build("colt_m4a1", "frag_nato")
        self.assertEqual(result.returncode, 0, result.stdout + logs)
        self.assertEqual(len(commands), 4)
        builds = [
            command for command in commands
            if command[command.index("--python") + 1] != "tools/screenshot.py"
        ]
        self.assertEqual(
            [command[command.index("--python") + 1] for command in builds],
            ["weapons/rifles/m16_family/build.py", "weapons/grenades/frag_nato/build.py"],
        )
        self.assertTrue(all("--bake" in command for command in builds))

    def test_out_dir_and_layout_send_masters_and_equipment_to_the_asset_repository(self):
        with tempfile.TemporaryDirectory() as assets:
            result, logs, commands = self.run_build(
                "--out-dir", assets, "--layout", "tango-down-assets", "colt_m4a1", "frag_nato")
            self.assertEqual(result.returncode, 0, result.stdout + logs)
            weapon = commands[0]
            self.assertEqual(weapon[weapon.index("--out") + 1], f"{assets}/weapons/m4_master.blend")
            self.assertEqual(commands[1][1], f"{assets}/weapons/m4_master.blend")
            self.assertIn(f"{assets}/equipment/kit/frag_nato.glb", commands[3])

    def test_armour_builds_and_lands_in_its_own_folder(self):
        with tempfile.TemporaryDirectory() as out:
            result, logs, commands = self.run_build("--out-dir", out, "--layout", "armoury",
                                                    "pasgt_helmet")
            self.assertEqual(result.returncode, 0, result.stdout + logs)
            build, shot = commands
            self.assertEqual(build[build.index("--python") + 1], "armour/helmets/pasgt/build.py")
            self.assertIn("--bake", build)
            self.assertIn(f"{out}/armour/pasgt_helmet.glb", shot)

    def test_steyr_aug_and_smoke_pouch_are_baked_and_the_pouch_follows_its_smoke(self):
        result, logs, commands = self.run_build("pouch_smoke", "smoke_nato", "steyr_aug")
        self.assertEqual(result.returncode, 0, result.stdout + logs)
        builds = [
            command for command in commands
            if command[command.index("--python") + 1] != "tools/screenshot.py"
        ]
        self.assertEqual(
            [command[command.index("--python") + 1] for command in builds],
            ["weapons/rifles/steyr_aug/build.py", "weapons/grenades/smoke_nato/build.py",
             "equipment/pouches/pouch_smoke/build.py"],
        )
        self.assertTrue(all("--bake" in command for command in builds))
        aug = builds[0]
        self.assertTrue(aug[aug.index("--out") + 1].endswith("/masters/aug_master.blend"))

    def test_smoke_colours_are_baked_together_and_shown_in_one_picture_of_their_own(self):
        with tempfile.TemporaryDirectory() as out:
            result, logs, commands = self.run_build("--out-dir", out, "--layout", "armoury",
                                                    "smoke_nato", "smoke_colours")
        self.assertEqual(result.returncode, 0, result.stdout + logs)
        self.assertEqual(len(commands), 4)
        violet, violet_shot, colours, row = commands
        script = "weapons/grenades/smoke_nato/build.py"
        self.assertEqual([c[c.index("--python") + 1] for c in (violet, colours)], [script, script])
        self.assertNotIn("--colour", violet)
        self.assertIn("--bake", colours)
        self.assertEqual(colours[colours.index("--colour") + 1], "red,green,yellow,white")
        self.assertTrue(violet_shot[violet_shot.index("--out") + 1].endswith("/smoke_nato/screenshot.png"))
        self.assertTrue(row[row.index("--out") + 1].endswith("/smoke_nato/screenshot_colours.png"))
        self.assertEqual(row[row.index("--glb") + 1].split(","),
                         [f"{out}/equipment/smoke_nato{suffix}.glb"
                          for suffix in ("", "_red", "_green", "_yellow", "_white")])


if __name__ == "__main__":
    unittest.main()
