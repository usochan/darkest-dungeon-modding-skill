"""Check a DD1 staging folder without writing to the game or the package."""
import argparse
import json
from pathlib import Path
from uuid import UUID


def local_file(root, name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("expected nonempty relative filename")
    relative = Path(name.replace("\\", "/"))
    if relative.anchor or ":" in name or ".." in relative.parts:
        raise ValueError(f"invalid relative path {name!r}")
    target = (root / relative).resolve()
    target.relative_to(root.resolve())
    return target


def audit(root, game=None):
    errors, warnings = [], []
    checked = {"manifest entries": 0, "banks": 0, "events": 0}
    if game is not None:
        checked["game bank references"] = 0
    manifest = root / "modfiles.txt"
    if manifest.exists():
        for i, row in enumerate(manifest.read_text(encoding="utf-8-sig").splitlines(), 1):
            if not row.strip():
                continue
            try:
                name, size = row.rsplit(None, 1)
                target = local_file(root, name)
                actual = target.stat().st_size
                if not target.is_file() or actual != int(size) or not actual:
                    raise ValueError(f"{name}: expected {size} bytes, found {actual}")
                checked["manifest entries"] += 1
            except (ValueError, OSError) as error:
                errors.append(f"modfiles.txt line {i}: {error}")
    else:
        warnings.append("no modfiles.txt; no upload inventory available yet")

    events = set()
    audio = root / "audio"
    for kind, field in (("load_order", "load_order"), ("guid_overrides", "event_guid_overrides")):
        for path in sorted(audio.glob(f"*.{kind}.json")):
            try:
                items = json.loads(path.read_text(encoding="utf-8-sig"))[field]
                if not isinstance(items, list):
                    raise ValueError(f"{field} must be an array")
                for item in items:
                    if kind == "load_order":
                        bank = local_file(audio, item)
                        if game is not None and not bank.exists():
                            base = local_file(game / "audio", item)
                            if base.is_file() and base.stat().st_size:
                                checked["game bank references"] += 1
                                warnings.append(f"{path.name}: verify game bank at runtime: {item}")
                                continue
                        if not bank.is_file() or bank.stat().st_size == 0:
                            raise ValueError(f"missing or empty bank {item}")
                        checked["banks"] += 1
                    else:
                        event = item["event_id"]
                        guid = UUID(item["guid_override"])
                        if not guid.int or not isinstance(event, str) or not event.startswith("event:/"):
                            raise ValueError("invalid event path or empty GUID")
                        scope = path.name.removesuffix(".guid_overrides.json").rsplit(".", 1)[-1]
                        if (scope, event) in events:
                            raise ValueError(f"duplicate override in {scope}: {event}")
                        events.add((scope, event))
                        checked["events"] += 1
            except (KeyError, ValueError, OSError, TypeError, AttributeError) as error:
                errors.append(f"{path.name}: {error}")
    if not (root / "project.xml").is_file() and not manifest.is_file():
        errors.append("expected a DD1 package root containing project.xml or modfiles.txt")
    for p in sorted(root.rglob("*.info.darkest")):
        warnings.append(f"review gameplay fields: {p.relative_to(root)}")
    return checked, warnings, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--game", type=Path, help="also look for absent bank files in GAME/audio")
    args = parser.parse_args()
    try:
        checked, warnings, errors = audit(args.package.resolve(), args.game)
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"ERROR: {error}\n")
    print(", ".join(f"{key}={value}" for key, value in checked.items()))
    for message in warnings:
        print(f"REVIEW: {message}")
    for message in errors:
        print(f"ERROR: {message}")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
