"""Exercise the public CLI with synthetic DD1 definitions and single-page stubs."""
import csv
import io
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

CHECK = Path(__file__).resolve().parents[1] / "scripts/check_case.py"
BOSS = "shambler"
CALF = "shambler_tentacle"
# Independent of case.json so a swapped actor, skill or FX cannot pass by construction.
ROWS = [
    (BOSS, "shamble_fwd", "attack_tentacle", "tentacle", "blood_splatter", ".area_pos_offset -100 0"),
    (BOSS, "shamble_back", "attack_spores", "spores", "blood_splatter",
     ".area_pos_offset -150 -75 .target_area_pos_offset 150 0"),
    (BOSS, "shambler_howl", "attack_howl", "howl", "stress_cloud",
     ".area_pos_offset -150 0 .target_area_pos_offset 150 0"),
    (CALF, "tentacle_slap", "attack_melee", "slap", "blood_splatter", ""),
]


class ShamblerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game = Path(tmp.name) / "game"
        self.package = Path(tmp.name) / "package"

    def check(self, *args, error=None):
        result = subprocess.run([sys.executable, "-X", "utf8", CHECK, "whale-shambler", *args],
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0 if error is None else 1, result.stderr)
        if error:
            self.assertIn(error, result.stderr)
        return result.stdout

    def test_plan(self):
        self.check()
        plan = list(csv.DictReader(io.StringIO(self.check("--plan"))))
        fields = ("actor", "skill", "animation", "caster_fx", "target_fx")
        self.assertEqual([tuple(row[k] for k in fields) for row in plan], [row[:5] for row in ROWS])
        for row in plan:
            self.assertEqual(row["fx_source"], "mod")
            for step in ("art", "render", "in_game", "subscription"):
                self.assertEqual(row[step], "TODO")

    def test_variants_and_target_fields(self):
        for subject in (BOSS, CALF):
            for tier in "ABCE":
                name = f"{subject}_{tier}"
                art = self.game / "monsters" / subject / name / f"{name}.art.darkest"
                art.parent.mkdir(parents=True)
                lines = [f'skill: .id "{sid}" .anim "{anim}" .fx "{fx}" .targchestfx "{target}" {pos}'
                         for actor, sid, anim, fx, target, pos in ROWS if actor == subject]
                art.write_text("\n".join(lines), encoding="utf-8-sig")
        self.check("--game", self.game)
        boss = self.game / "monsters/shambler/shambler_B/shambler_B.art.darkest"
        for path, old, new, error in [
            (boss, "-150 -75", "-150 0", "area_pos_offset"),
            (boss, "stress_cloud", "blood_splatter", "shambler_howl"),
            (art, "targchestfx", "targfx", "tentacle_slap"),
            (art, '"slap"', '"tentacle"', "tentacle_slap"),
            (art, "attack_melee", "attack_tentacle", "tentacle_slap"),
        ]:
            with self.subTest(old=old):
                text = path.read_text(encoding="utf-8-sig")
                path.write_text(text.replace(old, new), encoding="utf-8")
                self.check("--game", self.game, error=error)
                path.write_text(text, encoding="utf-8")
        art.unlink()
        self.check("--game", self.game, error="shambler_tentacle_E.art.darkest")

    def test_resource_only_package(self):
        root = self.package / "monsters"
        for subject in (BOSS, CALF):
            bodies = ["combat", "defend"] + (["dead"] if subject == BOSS else [])
            bodies += [r[2] for r in ROWS if r[0] == subject]
            effects = [r[3] for r in ROWS if r[0] == subject]
            for kind, names in (("anim", bodies), ("fx", effects)):
                folder = root / subject / kind
                folder.mkdir(parents=True)
                for name in names:
                    stem = f"{subject}.sprite.{name}"
                    (folder / f"{stem}.atlas").write_text(f"{stem}.png\nsize: 2,3\n", encoding="utf-8")
                    (folder / f"{stem}.skel").write_bytes(b"stub")
                    (folder / f"{stem}.png").write_bytes(
                        b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 2, 3))
        self.check("--package", self.package)
        for suffix in ("art", "info"):
            override = root / BOSS / f"shambler_A.{suffix}.darkest"
            override.touch()
            self.check("--package", self.package, error=override.name)
            override.unlink()
        page = root / BOSS / "anim/shambler.sprite.dead.atlas"
        original = page.read_bytes()
        page.write_bytes(original.replace(b"2,3", b"3,2"))
        self.check("--package", self.package, error="shambler.sprite.dead.png")
        page.write_bytes(original)
        (root / CALF / "fx/shambler_tentacle.sprite.slap.skel").unlink()
        self.check("--package", self.package, error="shambler_tentacle.sprite.slap.skel")


if __name__ == "__main__":
    unittest.main()
