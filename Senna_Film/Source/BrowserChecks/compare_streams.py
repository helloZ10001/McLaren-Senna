"""Compare the published web encodes with their actual 4K sources at 1080p."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

film = Path(__file__).resolve().parents[2]

load = lambda f: json.loads(f.read_bytes())
timeline = load(film / "Source/timeline.json")
assert timeline[0]["id"] == "Link" and timeline[0]["start"] == 0
assert sum(t["n"] for t in timeline) == 3240
studies = load(film / "Site/selection.json")["studies"]
lookup = {r["id"]: r for r in timeline}
full = ["feature", "fullhd", "feature-720", "feature-540"]
keys = [s["key"] for s in studies] + full
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--only", choices=keys, nargs="+", help="Run a subset of the comparisons")
parser.add_argument("--dest", default=os.environ.get("SENNA_DEST", str(film.parent / "Web")), help="Web directory with site/ or a fresh build")
args = parser.parse_args()
dest = Path(args.dest).resolve()
def web_inputs():
    if (dest / "release.json").is_file():
        return load(dest / "release.json")
    rows=[]
    for file in sorted((dest / "site/files").glob("*.mp4")):
        with file.open("rb") as f:
            sha=hashlib.file_digest(f,"sha256").hexdigest()
        if file.name.split(".")[-2]!=sha[:16]:
            raise ValueError(f"Changed web filename {file.name}")
        rows.append(dict(file=file.relative_to(dest/"site").as_posix(),bytes=file.stat().st_size,sha256=sha))
    return {"release": True, "files":rows}

register = web_inputs()
if not register["release"]:
    parser.error("Build the final release first")
binpath = shutil.which(os.environ.get("FFMPEG", "ffmpeg"))
if not binpath:
    parser.error("Set FFMPEG to an executable with libvmaf")
ff = str(Path(binpath).resolve())
out = (dest / "checks/review/Quality").resolve()
if out.is_relative_to(film):
    parser.error("Choose a build outside Senna_Film")
out.mkdir(parents=True, exist_ok=True)


def digest(f):
    with f.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def source(prefix):
    entries = [t for t in register["files"] if re.fullmatch(
        r"files/" + re.escape(prefix) + r"\.[0-9a-f]{16}\.mp4", t["file"])]
    if len(entries) != 1:
        raise ValueError(f"Missing or ambiguous web video {prefix}")
    entry = entries[0]
    p = dest / "site" / entry["file"]
    if digest(p) != entry["sha256"] or p.stat().st_size != entry["bytes"]:
        raise ValueError(f"Changed web video {prefix}")
    return p, entry


def summary(a):
    return dict(frames=len(a), mean=round(sum(a) / len(a), 3),
                p05=round(sorted(a)[len(a) // 20], 3),
                minimum=round(min(a), 3), lowestIndex=a.index(min(a)))


def run(key, reference, frames, tmp):
    path, item = source("senna-1080p" if key == "fullhd" else "stream-" + key)
    scale = ("scale=1920:1080:in_range=tv:out_range=tv:in_color_matrix=bt709:"
             "out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1")
    normal = "settb=AVTB,setpts=N*1000000/30"
    up = scale + "," if key in ("feature-720", "feature-540") else ""
    graph = (f"[0:v:0]{up}{normal}[dist];[1:v:0]trim=end_frame={frames},{scale},{normal}[ref];"
             f"[dist][ref]libvmaf=n_threads=5:shortest=1:log_fmt=json:log_path={key}.json")
    print("Comparing", key, frames, flush=True)
    subprocess.run([ff, "-nostdin", "-loglevel", "error", "-filter_complex_threads", "3",
                    "-threads", "3", "-i", str(path), "-threads", "4", *map(str, reference),
                    "-filter_complex", graph, "-an", "-sn", "-frames:v", str(frames),
                    "-f", "null", "-"], check=True, cwd=tmp)
    values = [r["metrics"]["vmaf"] for r in load(tmp / (key + ".json"))["frames"]]
    if len(values) != frames:
        raise ValueError(f"{key} returned {len(values)} of {frames} frames")
    details = {}
    if key in full:
        for shot in timeline:
            start = shot["start"]
            details[shot["id"]] = summary(values[start:start + shot["n"]])
    row = dict(key=key, sha256=item["sha256"], bytes=item["bytes"],
               mbps=round(item["bytes"] * 8 * 30 / (frames * 1e6), 3),
               **summary(values), shots=details)
    print(key, row["mean"], flush=True)
    return row


movie = film / "Senna_4K.mp4"
master = digest(movie)
report = {"metric": "VMAF at 1920x1080, 30 fps, downscaled 4K picture reference, 720 and 540 upscaled with Lanczos, libvmaf standard model",
          "master": master, "files": []}
with tempfile.TemporaryDirectory(prefix="senna-vmaf-") as scratch:
    tmp = Path(scratch)
    for item in studies:
        k = item["key"]
        if args.only and k not in args.only:
            continue
        clips = item["clips"]
        n = sum(size for _, size in clips)
        take = clips[0][0]
        if len(clips) > 1:
            if not item.get("clean"):
                raise ValueError("Multi-shot reference needs clean takes")
            lines = ["ffconcat version 1.0"]
            for shot, count in clips:
                if count != lookup[shot]["n"]:
                    raise ValueError("Edited clips need explicit in and out times")
                name = (film / "Project/Media" / (shot + ".mp4")).as_posix().replace("'", "'\\''")
                lines.extend([f"file '{name}'", "duration %.9f" % (count / 30)])
            script = tmp / "sequence.ffconcat"
            script.write_text("\n".join(lines) + "\n", encoding="utf8")
            inp = ["-f", "concat", "-safe", "0", "-i", script]
        elif item.get("clean"):
            inp = ["-i", film / "Project/Media" / (take + ".mp4")]
        else:
            inp = ["-ss", "%.8f" % (lookup[take]["start"] / 30), "-i", movie]
        report["files"].append(run(k, inp, n, tmp))
    for k in full:
        if not args.only or k in args.only:
            report["files"].append(run(k, ["-i", movie], sum(t["n"] for t in timeline), tmp))
result = out / ("StreamMetricsSubset.json" if args.only else "StreamMetrics.json")
result.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
print("Saved", result.name)

