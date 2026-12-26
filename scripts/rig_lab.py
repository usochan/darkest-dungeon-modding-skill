"""Sample the Rustport drawing-space rig. Python 3.9+, no game or Spine SDK."""
import argparse
import csv
import json
import math
import re
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1] / "demos" / "rustport"
PERIOD = {"maid": 3.2, "maid_broken": 2.45, "worker": 3.45}


def read_rig(path, curves):
    bones = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            name, parent, key = row["joint"], row["parent"], row["curve"]
            if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) or name == "root":
                raise ValueError(f"line {line}: bad joint {name}")
            if parent == name or (parent != "root" and parent not in bones):
                raise ValueError(f"line {line}: define parent {parent} first")
            if key not in curves:
                raise ValueError(f"line {line}: unknown curve {key}")
            numbers = [float(row[k]) for k in ("x", "y", "dx", "dy", "degrees", "delay_s", "cycles")]
            x, y, dx, dy, angle, delay, cycles = numbers
            if not all(map(math.isfinite, numbers)) or cycles < 1 or not cycles.is_integer():
                raise ValueError(f"line {line}: expected finite values and positive integer cycles")
            old = bones.setdefault(name, (parent, x, y, []))
            if old[:3] != (parent, x, y):
                raise ValueError(f"line {line}: inconsistent pivot/parent for {name}")
            old[3].append((dx, dy, angle, delay, curves[key], cycles))
    if not bones:
        raise ValueError("no joints")
    return bones


def curve(points, phase):
    phase %= 1
    for (a, u), (b, v) in zip(points, points[1:]):
        if phase <= b:
            t = (phase - a) / (b - a)
            return u + (v - u) * t * t * (3 - 2 * t)
    raise ValueError("curve does not cover full cycle")


def pose(bones, t, period, mute=(), sync=False):
    # Source drawing coordinates, positive y down, angles in degrees.
    world = {"root": (0, 0, 0)}
    for name, (parent, x, y, tracks) in bones.items():
        px, py, angle = world[parent]
        bx, by = bones[parent][1:3] if parent != "root" else (0, 0)
        x, y = x - bx, y - by
        theta = math.radians(angle)
        if name not in mute:
            for dx, dy, rot, delay, points, n in tracks:
                d = 0 if sync else delay
                f = curve(points, (t - d) * n / period) - curve(points, -d * n / period)
                x, y, angle = x + dx * f, y + dy * f, angle + rot * f
        c, s = math.cos(theta), math.sin(theta)
        world[name] = (px + x*c - y*s, py + x*s + y*c, angle)
    del world["root"]
    return world


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("rig", choices=PERIOD)
    cli.add_argument("--input", type=Path, help="use a modified joint CSV")
    cli.add_argument("--mute", action="append", default=[], help="disable a joint's local motion")
    cli.add_argument("--sync", action="store_true", help="zero delays only")
    cli.add_argument("--pair", nargs=2, metavar=("A", "B"), help="measure distance between two pivots")
    cli.add_argument("--csv", type=Path, help="write world-space samples to a NEW file")
    cli.add_argument("--html", type=Path, help="write an offline joint viewer to a NEW file")
    args = cli.parse_args()
    period = PERIOD[args.rig]
    try:
        curves = json.loads((DEMO / "curves.json").read_text(encoding="utf-8"))
        bones = read_rig(args.input or DEMO / (args.rig + ".csv"), curves)
        missing = set(args.mute + (args.pair or [])) - bones.keys()
        if missing:
            raise ValueError(f"unknown joints {sorted(missing)}")
        frames = [pose(bones, i/60, period, args.mute, args.sync)
                  for i in range(round(period * 60) + 1)]
        error = max(abs(a-b) for k in bones for a, b in zip(frames[0][k], frames[-1][k]))
        if error > 1e-6:
            raise ValueError(f"loop mismatch {error}")
        print(f"{args.rig}: {len(bones)} joints, {period}s, {len(frames)} samples, closure={error:.2g}")
        if args.pair:
            a, b = args.pair
            gaps = [math.dist(f[a][:2], f[b][:2]) for f in frames]
            peak = gaps.index(max(gaps))
            print(f"{a} / {b}: min={min(gaps):.2f} max={max(gaps):.2f} "
                  f"peak frame={peak} t={peak/60:.3f}s")
        for name in bones:
            x, y, r = zip(*(f[name] for f in frames))
            print(f"{name:14s}  span x={max(x)-min(x):6.2f}  y={max(y)-min(y):6.2f}  deg={max(r)-min(r):6.2f}")
        if args.csv:
            with args.csv.open("x", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["seconds", "joint", "world_x", "world_y", "world_deg"])
                for i, frame in enumerate(frames):
                    for name, values in frame.items():
                        writer.writerow([round(i/60, 6), name, *[round(v, 5) for v in values]])
        if args.html:
            with args.html.open("x", encoding="utf-8") as stream:
                parents = {k: v[0] for k, v in bones.items()}
                data = [[list(map(lambda x: round(x, 4), v)) for v in f.values()] for f in frames]
                stream.write(VIEW.replace("PARENTS", json.dumps(parents)).replace("FRAMES", json.dumps(data)))
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as err:
        cli.error(str(err))


VIEW = """<!doctype html><html lang="zh"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>锈港 · 关节检查</title>
<style>
body{background:#191a1c;color:#eed8ac;font:16px system-ui;text-align:center}
canvas{display:block;margin:auto;max-width:100%;max-height:70vh}
input{width:50%}button,select{font:inherit;background:#efd292;padding:.3em}
</style>
<h2>锈港 · 关节检查</h2>
<p>灰线是起始姿势，金线是父子关系，青色为所选关节的轨迹。短横线显示旋转。</p>
<select id="joint" aria-label="关节"></select> <button id="play">暂停</button>
<input id="time" type="range" min="0" value="0" aria-label="帧">
<canvas width="680" height="830"></canvas><output></output>
<script>
const parents=PARENTS, rows=FRAMES, names=Object.keys(parents);
const g=document.querySelector('canvas').getContext('2d');
const joint=document.querySelector('select'), bar=document.querySelector('input');
const btn=document.querySelector('button'), end=rows.length-1;
bar.max=end;
for(const n of names) joint.add(new Option(n,n));
joint.value=names.includes('key')?'key':names.at(-1);
let playing=true, start=performance.now();
function line(x,y,u,v,color,width=2){
  g.strokeStyle=color;g.lineWidth=width;g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.stroke();
}
function draw(now){
  if(playing) bar.value=Math.floor((now-start)*.06)%end;
  const i=+bar.value, j=joint.selectedIndex, [x,y,a]=rows[i][j];
  g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,680,830);
  const scale=names.includes('hammer')?1:1.4;
  g.setTransform(scale,0,0,scale,64,45);
  for(const k of [0,i]) rows[k].forEach(([u,v],m)=>{
    const p=names.indexOf(parents[names[m]]);
    if(p>=0)line(u,v,rows[k][p][0],rows[k][p][1],k===0?'#575452':'#cca364');
  });
  for(let k=1;k<=end;k++)line(...rows[k-1][j].slice(0,2),...rows[k][j].slice(0,2),'#5dfffa',3);
  rows[i].forEach(([u,v,r],m)=>{
    const c=j===m?'#5dfffa':'#ecdaba';g.fillStyle=c;
    g.beginPath();g.arc(u,v,m===j?5:3,0,7);g.fill();
    line(u,v,u+24*Math.cos(r*Math.PI/180),v+24*Math.sin(r*Math.PI/180),c);
    if(j===m){g.font='bold 16px monospace';g.fillText(names[m],u+7,v-10)}
  });
  document.querySelector('output').textContent=(i/60).toFixed(3)+' s · '+joint.value+
    '  ('+x.toFixed(2)+', '+y.toFixed(2)+')  '+a.toFixed(2)+'°';
  requestAnimationFrame(draw);
}
bar.oninput=()=>{playing=false;btn.textContent='播放'};
btn.onclick=()=>{playing=!playing;start=performance.now()-bar.value/0.06;btn.textContent=playing?'暂停':'播放'};
requestAnimationFrame(draw);
</script></html>"""


if __name__ == "__main__":
    main()
