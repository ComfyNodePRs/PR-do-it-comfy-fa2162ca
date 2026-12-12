#!/usr/bin/env python3
"""Build the creative gallery from a Fuobe checkout.

Every still Fuobe ships as a preview (presets, worked examples, templates,
film looks, FX before/after pairs, live-edit steps) is resized to a small
WebP under docs/gallery/, and a curated set of preset clips becomes short
looping animated WebPs. gallery.json ties each picture to the preset or
recipe that makes it, so an agent (or a person) can go from "that one" to
the exact `run` call.

    python3 scripts/build_gallery.py /path/to/Fuobe

Needs Pillow (with WebP and AVIF) and ffmpeg. The previews are Fuobe's own
renders, MIT licensed; see NOTICE.md.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "gallery"

THUMB_W = 360          # preset and template thumbnails
PAIR_W = 320           # example inputs and outputs
QUALITY = 72

# Preset clips turned into loops: the ones Fuobe itself put in its showcase
# reels, plus a few more of each kind.
LOOPS = [
    # motions
    "motion-dolly-in", "motion-dreamy-flow", "motion-glam", "motion-crane-up",
    "motion-slow-motion", "motion-super-dolly-in", "motion-arc-left",
    "motion-lazy-susan", "motion-crane-down", "motion-snorricam",
    "motion-aerial-pullback", "motion-crash-zoom-in", "motion-fpv-drone",
    "motion-bullet-time", "motion-360-orbit", "motion-hyperlapse",
    "motion-whip-pan", "motion-catwalk", "motion-dolly-zoom-in", "motion-earth-zoom-out",
    # effects
    "effect-sand-storm", "effect-outfit-switch", "effect-wind-to-face",
    "effect-levitation", "effect-nature-bloom", "effect-lens-flare",
    "effect-dirty-lens", "effect-train-rush", "effect-display-transition",
    "effect-pearl-earring", "effect-blue-depth", "effect-film-colors",
    "effect-disintegration", "effect-angel-wings", "effect-freezing",
    "effect-paint-splash", "effect-portal", "effect-tiny-planet",
    "effect-northern-lights", "effect-origami",
    # apps
    "app-outfit-swap", "app-head-swap", "app-restore-photo", "app-photo-to-3d",
    "app-relight", "app-colorize", "app-tap-to-recolor", "app-steam-it",
    "app-upscale", "app-product-shot", "app-makeup-studio", "app-hairstyle-try-on",
    "app-3d-figure", "app-product-360", "app-sketch-to-real", "app-plushies",
    "app-giant-product", "app-bring-to-life", "app-comic-book", "app-macroshot-product",
]

# Fuobe's own showcase reels, re-encoded as animated WebP for the README.
SHOWCASES = ["motions", "effects", "apps", "fx", "3d", "live-edit"]

TEMPLATE_GROUPS = ["marketing", "shorts", "photodump", "influencer", "soul",
                   "fashion", "starters", "content-factory", "examples", "canvas"]


def humanize(stem: str) -> str:
    stem = re.sub(r"^[a-z0-9]+\.", "", stem)          # "c2a.eau-de-verre" -> "eau-de-verre"
    words = re.split(r"[-_]+", stem)
    return " ".join(w if w.isupper() else w.capitalize() for w in words if w)


def still(src: Path, dst: Path, width: int) -> dict:
    dst.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        if im.width > width:
            h = round(im.height * width / im.width)
            im = im.resize((width, h), Image.LANCZOS)
        im.save(dst, "WEBP", quality=QUALITY, method=6)
        return {"w": im.width, "h": im.height}


def loop(src: Path, dst: Path, width: int, seconds: float, fps: int, q: int) -> bool:
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y", "-t", str(seconds), "-i", str(src),
           "-vf", f"fps={fps},scale={width}:-2:flags=lanczos",
           "-an", "-c:v", "libwebp", "-lossless", "0", "-q:v", str(q),
           "-compression_level", "6", "-loop", "0", str(dst)]
    return subprocess.run(cmd).returncode == 0


def rel(p: Path) -> str:
    return p.relative_to(OUT).as_posix()


def main(fuobe: Path) -> None:
    pub = fuobe / "public"
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    presets = {}
    for kind in ("motions", "effects", "apps"):
        for p in json.loads((ROOT / "presets" / f"{kind}.json").read_text()):
            presets[p["id"]] = (kind, p)

    gallery: dict = {"source": "https://github.com/workingprototype/Fuobe",
                     "licence": "MIT (Fuobe contributors)", "presets": [],
                     "templates": [], "looks": [], "fx": [], "liveEdit": [],
                     "showcases": [], "more": []}

    # 1. Presets: a thumbnail each, a worked example where Fuobe has one,
    #    and a loop for the curated set.
    prev = pub / "previews" / "presets"
    ex_root = pub / "examples"
    for src in sorted(prev.glob("*.jpg")):
        pid = src.stem
        kind, p = presets.get(pid, ("fx", None))
        entry = {
            "id": pid, "kind": kind,
            "name": p["name"] if p else humanize(pid.split("-", 1)[1]),
            "category": p.get("category") if p else "Studio",
            "description": p.get("description", "") if p else "",
            "recipe": p.get("recipe") if p else None,
            "ready": bool(p and p.get("ready")),
            "preset": bool(p),
            "inputs": [i["key"] for i in p.get("inputs", [])] if p else [],
            "userPrompt": p.get("userPrompt") if p else None,
            "thumb": None, "examples": [],
        }
        dst = OUT / "presets" / f"{pid}.webp"
        entry.update(still(src, dst, THUMB_W))
        entry["thumb"] = rel(dst)
        if pid in LOOPS and (prev / f"{pid}.mp4").exists():
            ldst = OUT / "loops" / f"{pid}.webp"
            if loop(prev / f"{pid}.mp4", ldst, 288, 3.0, 12, 60):
                entry["loop"] = rel(ldst)
        exdir = ex_root / pid
        if exdir.is_dir():
            for n in sorted(exdir.iterdir(), key=lambda d: d.name):
                if not n.is_dir():
                    continue
                ex = {"inputs": [], "output": None}
                for f in sorted(n.glob("in-*.jpg")) + sorted(n.glob("in-*.png")):
                    role = f.stem[3:]
                    d = OUT / "examples" / pid / n.name / f"in-{role}.webp"
                    still(f, d, PAIR_W)
                    ex["inputs"].append({"role": role, "src": rel(d)})
                for cand in ("out-peak.jpg", "out.jpg", "show.peak.webp"):
                    f = n / cand
                    if f.exists():
                        d = OUT / "examples" / pid / n.name / "out.webp"
                        still(f, d, PAIR_W)
                        ex["output"] = rel(d)
                        break
                if ex["inputs"] or ex["output"]:
                    entry["examples"].append(ex)
        gallery["presets"].append(entry)

    # Examples for tools that are not presets (genjutsu, inpaint, upscale ...).
    for exdir in sorted(ex_root.iterdir()):
        if not exdir.is_dir() or (prev / f"{exdir.name}.jpg").exists():
            continue
        exs = []
        for n in sorted(d for d in exdir.iterdir() if d.is_dir()):
            ex = {"inputs": [], "output": None}
            for f in sorted(n.glob("in-*.jpg")) + sorted(n.glob("in-*.png")):
                d = OUT / "examples" / exdir.name / n.name / f"in-{f.stem[3:]}.webp"
                still(f, d, PAIR_W)
                ex["inputs"].append({"role": f.stem[3:], "src": rel(d)})
            for cand in ("out-peak.jpg", "out.jpg", "show.peak.webp", "show.poster.webp"):
                f = n / cand
                if f.exists():
                    d = OUT / "examples" / exdir.name / n.name / "out.webp"
                    still(f, d, PAIR_W)
                    ex["output"] = rel(d)
                    break
            if ex["inputs"] or ex["output"]:
                exs.append(ex)
        if exs:
            gallery["more"].append({"id": exdir.name, "name": humanize(exdir.name), "examples": exs})

    # 2. Templates: every thumbnail, by group.
    troot = pub / "previews" / "templates"
    for group in TEMPLATE_GROUPS:
        gdir = troot / group / "thumbs"
        if not gdir.is_dir():
            gdir = troot / group
        seen = set()
        for f in sorted(gdir.iterdir()):
            if f.suffix.lower() not in (".jpg", ".jpeg", ".webp", ".avif", ".png"):
                continue
            stem = f.name.split(".")[0] if not re.match(r"^[a-z0-9]+\.", f.name) else ".".join(f.name.split(".")[:2])
            if stem in seen:
                continue
            seen.add(stem)
            d = OUT / "templates" / group / f"{stem}.webp"
            size = still(f, d, THUMB_W)
            gallery["templates"].append({"group": group, "name": humanize(stem), "src": rel(d), **size})

    # 3. Film looks.
    for f in sorted((pub / "previews" / "film-looks").glob("*.320.webp")):
        look = f.name.split(".")[0]
        d = OUT / "looks" / f"{look}.webp"
        size = still(f, d, THUMB_W)
        gallery["looks"].append({"id": look, "name": humanize(look), "src": rel(d), **size})

    # 4. FX before and after.
    for tool in sorted((pub / "previews" / "fx").iterdir()):
        if not tool.is_dir():
            continue
        pair = {}
        for side in ("before", "after"):
            cands = sorted(tool.glob(f"{side}.*.webp")) or sorted(tool.glob(f"{side}.*.avif"))
            if cands:
                d = OUT / "fx" / tool.name / f"{side}.webp"
                still(cands[0], d, 480)
                pair[side] = rel(d)
        if pair:
            gallery["fx"].append({"id": tool.name, "name": humanize(tool.name), **pair})

    # 5. Live edit, step by step.
    le = pub / "previews" / "live-edit"
    steps_dir = next((d for d in sorted(le.iterdir()) if d.is_dir() and list(d.glob("*.webp"))), None)
    if steps_dir:
        for f in sorted(steps_dir.glob("*.webp")):
            d = OUT / "live-edit" / f"{f.stem}.webp"
            still(f, d, 480)
            gallery["liveEdit"].append(rel(d))

    # 6. Release stills, kinetic stills and home stills.
    for sub, pattern in (("release", "**/*.480.webp"), ("kinetic", "*.webp"), ("home", "*.avif")):
        seen = set()
        for f in sorted((pub / "previews" / sub).glob(pattern)):
            name = f.name.split(".")[0]
            if sub == "home":                       # one size of each
                base = re.sub(r"-\d+$", "", name)
                if base in seen:
                    continue
                seen.add(base)
                name = base
            d = OUT / sub / f"{f.parent.name}-{name}.webp" if sub == "release" else OUT / sub / f"{name}.webp"
            size = still(f, d, 480)
            gallery["more"].append({"id": f"{sub}/{d.stem}", "name": humanize(re.sub(r"-\d+$", "", name)),
                                    "group": sub, "src": rel(d), **size})

    # 7. Showcase reels for the README.
    for s in SHOWCASES:
        src = fuobe / "docs" / "media" / "gifs" / f"showcase-{s}.mp4"
        d = OUT / "showcase" / f"{s}.webp"
        if src.exists() and loop(src, d, 720, 8.0, 12, 55):
            gallery["showcases"].append({"id": s, "src": rel(d)})

    (OUT / "gallery.json").write_text(json.dumps(gallery, indent=1))
    n = sum(1 for _ in OUT.rglob("*.webp"))
    mb = sum(f.stat().st_size for f in OUT.rglob("*")) / 1e6
    print(f"{n} pictures, {mb:.1f} MB; presets {len(gallery['presets'])}, "
          f"loops {sum(1 for p in gallery['presets'] if 'loop' in p)}, "
          f"templates {len(gallery['templates'])}, looks {len(gallery['looks'])}, "
          f"fx {len(gallery['fx'])}, more {len(gallery['more'])}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]).resolve())
