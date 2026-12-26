"""Trace a DD1 named-mash CSV (Rustport layout). No writes or DM decoding."""
import argparse
import csv
import re
import shlex
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "demos" / "rustport" / "route"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.reader(f, strict=True)


def read_mashes(path):
    groups = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.lstrip().startswith("named:"):
            continue
        words = shlex.split(line)
        name = words[words.index(".name")+1]
        actors = []
        for word in words[words.index(".types")+1:]:
            if word.startswith("."):
                break
            actors.append(word)
        if not actors or name in groups:
            raise ValueError(f"empty or repeated named mash {name}")
        groups[name] = actors
    return groups


def check(root, name, zone, difficulty, goal, files):
    base = root / "dungeons" / zone
    groups = read_mashes(base / f"named.{zone}.{difficulty}.mash.darkest")
    props = {}
    types = {}
    for p in sorted((root / "curios").glob("*curio_props.csv")):
        for row in rows(p):
            if len(row) > 2 and row[0] and row[0] != "Curio Prop Name":
                if row[0] in props:
                    raise ValueError(f"duplicate prop {row[0]}")
                props[row[0]] = row[2]
    for p in sorted((root / "curios").glob("*curio_type_library.csv")):
        current = None
        for row in rows(p):
            if len(row) > 2 and row[1].isdigit():
                current = row[2]
                if current in types:
                    raise ValueError(f"duplicate curio type {current}")
                types[current] = []
            if len(row) > 4 and row[4] == "Summon" and row[5:6] not in ([], [""]):
                if current is None or len(row) < 8 or not row[7]:
                    raise ValueError(f"unresolved Summon in {p.name}")
                types[current].append(row[7])
    tiles, starts, seen = {}, [], set()
    for y, row in enumerate(rows(root / "maps" / (name+".csv")), 1):
        if y <= 2:
            continue  # legend and settings
        for x, cell in enumerate(row, 1):
            if not cell.strip():
                continue
            items = cell.strip().split(";")
            if items[0] not in ("room", "c"):
                raise ValueError(f"R{y}C{x} unsupported cell: {cell}")
            data = {k: v for k, _, v in (s.partition("=") for s in items[1:])}
            tiles[x,y] = (items[0], data)
            if "entrance" in data:
                if items[0] != "room":
                    raise ValueError("entrance must be a room")
                starts.append((x,y))
    if len(starts) != 1:
        raise ValueError(f"expected one entrance, found {len(starts)}")
    todo = starts.copy()
    reached = set()
    while todo:
        x, y = pos = todo.pop()
        if pos not in tiles or pos in reached:
            continue
        reached.add(pos)
        todo.extend([(x-1,y),(x+1,y),(x,y-1),(x,y+1)])
    if len(reached) != len(tiles):
        raise ValueError(f"disconnected cells (col,row): {sorted(tiles.keys()-reached)}")
    required = [root / "maps" / (name+".dm")]
    encounters = 0
    for (x,y), (kind,data) in tiles.items():
        where = f"R{y}C{x}"
        if "texture" in data:
            required.append(base / f"{zone}.{data['texture']}.png")
        links = []
        if "mash" in data:
            links.append(("direct",data["mash"]))
        if "curio" in data:
            prop = data["curio"]
            key = props.get(prop)
            if key not in types:
                raise ValueError(f"{where} unresolved prop/type: {prop} -> {key}")
            print(where, "curio", prop, "->", key)
            links.extend(("Summon", m) for m in types[key])
        for source, group in links:
            if group not in groups:
                raise ValueError(f"{where} missing named mash: {group}")
            actors = groups[group]
            print(where, source, group, "->", *actors)
            seen.update(actors)
            encounters += 1
    if goal and goal not in seen:
        raise ValueError(f"no referenced encounter contains {goal}")
    if files:
        for actor in sorted(seen):
            folder = root / "monsters" / actor.rsplit("_", 1)[0] / actor
            required.extend(folder / f"{actor}.{part}.darkest" for part in ("info","art"))
        for p in required:
            if not p.is_file() or not p.stat().st_size:
                raise ValueError(f"missing/empty: {p}")
    rooms = sum(k == "room" for k, _ in tiles.values())
    print(f"{rooms} rooms, {len(tiles)-rooms} corridors, {encounters} encounter references")
    print("Static CSV only. No DM parsing, game reachability, probabilities or quest completion.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", nargs="?", type=Path, default=DEMO)
    cli.add_argument("--map", default="airift_01")
    cli.add_argument("--zone", default="airift")
    cli.add_argument("--difficulty", type=int, default=3)
    cli.add_argument("--goal", help="monster class ID to find in referenced encounters")
    cli.add_argument("--files", action="store_true", help="also require local DM, texture and actor files")
    a = cli.parse_args()
    try:
        for value in (a.map, a.zone):
            if not re.fullmatch(r"[\w-]+", value):
                raise ValueError("expected plain map and dungeon names")
        check(a.root, a.map, a.zone, a.difficulty, a.goal, a.files)
    except (OSError, ValueError, IndexError, csv.Error) as err:
        cli.error(str(err))
