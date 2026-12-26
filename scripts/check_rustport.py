"""Smoke tests for the bundled production lessons. Needs Python 3.9+ only."""
import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / "demos" / "rustport"


class Rustport(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.tmp = Path(work.name)

    def command(self, name, *args, success=True):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", HERE / (name + ".py"), *args],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        self.assertEqual(result.returncode == 0, success, result.stdout)
        return result.stdout

    def test_rigs(self):
        for name, count, frames in (("maid", 14, 193), ("maid_broken", 17, 148), ("worker", 20, 208)):
            path = self.tmp / (name + ".csv")
            self.command("rig_lab", name, "--csv", path)
            with path.open(encoding="utf-8") as data:
                rows = list(csv.DictReader(data))
            self.assertEqual(len(rows), count * frames)
            self.assertEqual(len({(r["world_x"],r["world_y"]) for r in rows if r["joint"] == "feet"}), 1)
            self.assertNotEqual(rows[0]["seconds"], rows[-1]["seconds"])
        pin = self.tmp / "test.csv"
        raw = (DEMO / "maid.csv").read_text(encoding="utf-8")
        pin.write_text(raw.rstrip() + "\nhand_mark,hand,282,237,0,0,0,0,coil,1\n"
                       "skirt_mark,skirt,282,237,0,0,0,0,coil,1\n", encoding="utf-8")
        summary = self.command("rig_lab", "maid", "--input", pin, "--pair", "hand_mark", "skirt_mark")
        self.assertIn("max=5.84 peak frame=99", summary)
        pin.write_text(raw.replace("key,shaft", "key,key"), encoding="utf-8")
        self.command("rig_lab", "maid", "--input", pin, success=False)

    def test_route(self):
        root = self.tmp / "route"
        shutil.copytree(DEMO / "route", root)
        self.command("check_route", root, "--goal", "airift_arbiter_B")
        self.command("check_route", root, "--goal", "airift_watcher_B", success=False)
        for file, source, replacement in (
            ("curios/airift_curio_type_library.csv", "airift_apex", "typo"),
            ("maps/airift_01.csv", "room;entrance;texture", "room;texture"),
            ("maps/airift_01.csv", "c;texture=corridor_wall.00", ""),
        ):
            path = root / file
            text = path.read_text(encoding="utf-8")
            self.assertIn(source, text)
            path.write_text(text.replace(source, replacement, 1), encoding="utf-8")
            self.command("check_route", root, success=False)
            path.write_text(text, encoding="utf-8")

    def test_audio(self):
        mod, game = self.tmp / "mod", self.tmp / "game"
        for folder in (mod, game):
            (folder / "audio").mkdir(parents=True)
        (mod / "project.xml").write_text("<x/>", encoding="utf-8")
        (mod / "audio/test.raid.load_order.json").write_text('{"load_order":["base.bank"]}', encoding="utf-8")
        (game / "audio/base.bank").write_bytes(b"stand-in")
        self.command("audit_package", mod, success=False)
        self.command("audit_package", mod, "--game", game)
        (mod / "audio/base.bank").touch()
        self.command("audit_package", mod, "--game", game, success=False)


if __name__ == "__main__":
    unittest.main()
