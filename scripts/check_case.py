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


def shambler_art(path, skills):
    """Compare the fields used by these single-line monster skill definitions."""
    present(path)
    rows = {}
    for line in path.read_text("utf-8-sig").splitlines():
        line = line.partition("//")[0].strip()
        if not line.startswith("skill:"):
            continue
        fields = dict(re.findall(r'\.(\w+)\s+"([^"]*)"', line))
        name = fields.get("id")
        require(name and name not in rows, f"{path}: missing or duplicate ID {name!r}")
        rows[name] = fields, line
    require(set(rows) == {s["id"] for s in skills}, f"{path}: unexpected skill list {list(rows)}")
    for skill in skills:
        name = skill["id"]
        fields, line = rows[name]
        for key, value in (("anim", skill["anim"]), ("fx", skill["fx"]), ("targchestfx", skill["target"])):
            require(fields.get(key) == value, f"{path} {name} .{key}: expected {value}, got {fields.get(key)}")
        require(not re.search(r"\.targfx\b", line), f"{path} {name}: unexpected .targfx")
        for key in ("area_pos_offset", "target_area_pos_offset"):
            match = re.search(rf"\.{key}\b(.*?)(?=\s+\.\w+|$)", line)
            actual = match[1].split() if match else []
            require(actual == [str(n) for n in skill.get(key, [])],
                    f"{path} {name} .{key}: expected {skill.get(key)}, got {actual}")


def inspect_shambler(folder, data, args):
    actors = data["actors"]
    expected = {"shambler": (3, 6, 42), "shambler_tentacle": (1, 3, 6)}
    require(sorted(a["subject"] for a in actors) == sorted(expected), "expected Shambler and its summon")
    require(data["tiers"] == list("ABCE"), "expected variants A, B, C, E")
    with (folder / "layers.csv").open(encoding="utf-8-sig", newline="") as source:
        layers = list(csv.DictReader(source))
    require(len(layers) == 48, "expected 48 combat slots")
    plan = []
    for actor in actors:
        subject = actor["subject"]
        skills = actor["skills"]
        animations = set(actor["extra_animations"]) | {s["anim"] for s in skills}
        effects = {s["fx"] for s in skills if s["replace_fx"] and s["fx"]}
        slots = [r for r in layers if r["actor"] == subject]
        count, body_count, slot_count = expected[subject]
        require(actor["root"] == f"monsters/{subject}", f"{subject}: wrong asset root")
        require(len(skills) == len({s["id"] for s in skills}) == len(effects) == count
                and len(animations) == body_count, f"{subject}: check skill IDs, bodies and FX")
        require([int(r["order"]) for r in slots] == list(range(1, slot_count + 1))
                and len({r["slot"] for r in slots}) == slot_count, f"{subject}: check draw order")
        for row in slots:
            require(row["slot_bone"] and row["region"] and
                    (row["type"] == "region" or (row["type"] == "weighted" and row["weight_bones"])),
                    f"{subject}: incomplete binding for {row['slot']}")
        for s in skills:
            plan.append([s["id"], s["anim"], s["fx"], "mod", s["target"], s["check"],
                         *(["TODO"] * 4), subject])
        if args.game:
            for tier in data["tiers"]:
                variant = f"{subject}_{tier}"
                shambler_art(args.game / actor["root"] / variant / f"{variant}.art.darkest", skills)
        if args.package:
            root = args.package / actor["root"]
            for path in root.rglob("*.darkest"):
                require(not path.name.endswith((".art.darkest", ".info.darkest")),
                        f"{path}: unexpected override in this art-only package")
            for kind, names in (("anim", animations), ("fx", effects)):
                for name in sorted(names):
                    check_page(root, actor, kind, name)
    if args.plan:
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(["skill", "animation", "caster_fx", "fx_source", "target_fx", "check",
                      "art", "render", "in_game", "subscription", "actor"])
        out.writerows(plan)
        return
    print("whale-shambler: skills=4 animations=9 custom_fx=4 combat_slots=48")
    if args.game:
        print("OK: game art mappings and offsets, 8 files (A/B/C/E)")
    if args.package:
        print("OK: package page names, PNG header sizes, nonempty skeletons, no actor art/info overrides")
    if not args.game and not args.package:
        print("OK: demo index, combat bindings and media only. No game or package checked.")


def inspect(case, args):
    folder = DEMOS / case
    data = json.loads((folder / "case.json").read_text("utf-8-sig"))
    for name in data["media"]:
        present(folder / name)
    if case == "whale-shambler":
        return inspect_shambler(folder, data, args)
    skills = data["skills"]
    require(len(set(s["id"] for s in skills)) == len(skills), "duplicate skill ID")
    animations = set(data["extra_animations"]) | {s["anim"] for s in skills}
    effects = {s["fx"] for s in skills if s["replace_fx"]}
    counts = len(skills), len(animations), len(effects)
    expected = {"grok": (7, 14, 5)}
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
    ap.add_argument("case", choices=["grok", "whale-shambler"])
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
