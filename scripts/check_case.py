"""Read-only DD1 lesson checker. Only the two documented, single-page layouts."""
import argparse
import csv
import json
from pathlib import Path
import re
import struct
import sys

DEMOS = Path(__file__).resolve().parents[1] / "demos"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def present(path):
    require(path.is_file() and path.stat().st_size > 0, f"missing or empty: {path}")


def definitions(root, data):
    for name in data["definitions"]:
        path = root / name
        present(path)
        rows = {}
        for line in path.read_text("utf-8-sig").splitlines():
            if not line.strip().startswith(("combat_skill:", "skill:")):
                continue
            fields = dict(re.findall(r'\.(\w+)\s+"([^"]*)"', line))
            if "id" in fields:
                rows[fields["id"]] = fields
        for skill in data["skills"]:
            row = rows.get(skill["id"], {})
            for key in ("anim", "fx", "target"):
                value = (row.get("targfx") or row.get("targchestfx", "")) if key == "target" else row.get(key)
                require(value == skill[key], f"{path} {skill['id']} {key}: expected {skill[key]!r}, got {value!r}")


def check_page(root, data, folder, name):
    stem = f"{data['subject']}.sprite.{name}"
    atlas = root / folder / (stem + ".atlas")
    present(atlas)
    present(atlas.with_suffix(".skel"))
    lines = atlas.read_text("utf-8-sig").strip().splitlines()
    require(len(lines) >= 2 and lines[0] == stem + ".png", f"{atlas}: check first page name")
    sizes = [s for s in lines if s.startswith("size:")]
    require(len(sizes) == 1, f"{atlas}: expected a single page with one size header")
    expected = tuple(map(int, sizes[0].split(":")[1].split(",")))
    folders = [root / s / folder for s in data["skins"]] if folder == "anim" else []
    for directory in folders or [atlas.parent]:
        png = directory / lines[0]
        present(png)
        with png.open("rb") as f:
            hdr = f.read(24)
        require(hdr.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR") and len(hdr) == 24,
                f"{png}: bad PNG header")
        actual = struct.unpack(">II", hdr[16:])
        require(actual == expected, f"{png}: {actual} differs from {atlas} {expected}")


def inspect(case, args):
    folder = DEMOS / case
    data = json.loads((folder / "case.json").read_text("utf-8-sig"))
    for name in data["media"]:
        present(folder / name)
    skills = data["skills"]
    require(len(set(s["id"] for s in skills)) == len(skills), "duplicate skill ID")
    animations = set(data["extra_animations"]) | {s["anim"] for s in skills}
    effects = {s["fx"] for s in skills if s["replace_fx"]}
    counts = len(skills), len(animations), len(effects)
    expected = {"grok": (7, 14, 5), "necromancer-fox": (3, 4, 3)}
    require(counts == expected[case], f"unexpected case counts {counts}")
    if args.plan:
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(["skill", "animation", "caster_fx", "fx_source", "target_fx", "check",
                      "art", "render", "in_game", "subscription"])
        for s in skills:
            out.writerow([s["id"], s["anim"], s["fx"], "mod" if s["replace_fx"] else "game",
                          s["target"], s["check"], *(["TODO"] * 4)])
        return
    print(f"{case}: skills={counts[0]} animations={counts[1]} custom_fx={counts[2]}")
    if args.game:
        definitions(args.game / data["root"], data)
        print("OK: game art mappings", len(data["definitions"]))
    if args.package:
        root = args.package / data["root"]
        if not data["skins"]:
            definitions(root, data)
        for name in sorted(animations):
            check_page(root, data, "anim", name)
        for name in sorted(effects):
            check_page(root, data, "fx", name)
        print("OK: package page names, PNG header sizes, nonempty skeleton files")
    if not args.game and not args.package:
        print("OK: demo index and media only. No game or package checked.")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", choices=["grok", "necromancer-fox"])
    ap.add_argument("--game", type=Path, help="DD1 game root")
    ap.add_argument("--package", type=Path, help="full case package root, not the demo folder")
    ap.add_argument("--plan", action="store_true", help="print a fresh CSV test plan only")
    args = ap.parse_args()
    if args.plan and (args.game or args.package):
        ap.error("run --plan separately")
    try:
        inspect(args.case, args)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
