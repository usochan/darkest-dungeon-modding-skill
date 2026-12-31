"""Measure local triangle strain on a sampled 2D rig. Python 3.9+, no game needed."""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "demos" / "rustport" / "thread.csv"
NAMES = "ax ay bx by cx cy".split()


def area2(p):
    ax, ay, bx, by, cx, cy = p
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)


def measure(frames):
    """One stable triangle ID. Include the loop endpoint in a looping clip."""
    if len(frames) < 2:
        raise ValueError("need at least two frames")
    base = area2(frames[0][2])
    if abs(base) < 1e-10:
        raise ValueError("degenerate reference triangle")
    prev = None
    samples = []
    for number, time, p in frames:
        if prev and (number <= prev[0] or time <= prev[1]):
            raise ValueError("non-increasing frame or time")
        if not all(map(math.isfinite, [time, *p])):
            raise ValueError("non-finite sample")
        ratio = area2(p) / base
        if not math.isfinite(ratio) or ratio <= 0:
            raise ValueError(f"triangle collapsed or flipped at frame {number}")
        samples.append((ratio, time))
        prev = (number, time)
    drift = max(abs(x - y) for x, y in zip(frames[0][2], frames[-1][2]))
    return min(samples), max(samples), drift


def scan(path):
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as src:
        for n, row in enumerate(csv.DictReader(src), 2):
            try:
                key = tuple(row[k].strip() for k in ("version", "clip", "part"))
                if not all(key):
                    raise ValueError("empty group")
                p = tuple(float(row[k]) for k in NAMES)
                groups[key].append((int(row["frame"]), float(row["time"]), p))
            except (KeyError, AttributeError, TypeError, ValueError) as err:
                raise ValueError(f"{path.name}:{n}: {err}") from err
    if not groups:
        raise ValueError("no motion samples")
    for key, frames in groups.items():
        try:
            yield key, measure(frames)
        except ValueError as err:
            raise ValueError(f"{'/'.join(key)}: {err}") from err


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path, default=DEMO)
    args = parser.parse_args()
    try:
        for key, ((lo, t0), (hi, t1), drift) in scan(args.csv):
            print(f"{'/'.join(key):32}  {lo:6.1%} @ {t0:.3f}s  "
                  f"{hi:6.1%} @ {t1:.3f}s  end offset {drift:.6g}")
    except (ValueError, OSError, csv.Error) as err:
        parser.exit(1, f"ERROR: {err}\n")


if __name__ == "__main__":
    main()
