#!/usr/bin/env python3
"""Keep every copy of the recipe and gallery facts in step with their sources. Stdlib only.

Sources (edit these, or rebuild them from Fuobe with import_fuobe.py and build_gallery.py):

    recipes/<id>/recipe.json   one card per recipe: status, needs, licence, GPU test result
    presets/*.json             motions, effects and apps
    docs/gallery/gallery.json  the gallery pictures (GPU renders, can't be rebuilt in CI)

Generated from them (don't edit by hand):

    recipes/index.json         one line per card, for fast search
    presets/*.json "ready"     true when the preset's recipe is ready
    gallery.json "ready"       the same, for the gallery's presets
    GALLERY.md                 the gallery page
    counts in prose            "284 recipes", "187 ready" ... in README.md, pyproject.toml,
                               the plugin manifest, banner, diagram and pages (see CLAIMS)

    python3 scripts/sync.py          rewrite whatever is out of date
    python3 scripts/sync.py --check  exit 1 if anything is out of date (tests/test_sync.py runs this in CI)
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G = "docs/gallery/"
KINDS = ("motions", "effects", "apps")

# Every place prose quotes a count. Each pattern's groups are filled with the keys listed, in order.
# A pattern that stops matching is an error, so a count can't drift out of sync unnoticed.
SHIPPED_JS = "docs/duet/assets/index-*.js"  # built from site/ by hand; see site/README.md
CLAIMS = [
    ("README.md", r"│ (\d+) recipes", ["recipes"]),
    ("README.md", r"│ (\d+) presets · 6 tools", ["presets"]),
    ("README.md", r"\*\*(\d+) recipes\*\* \| ComfyUI graphs with named, typed inputs\. (\d+) run straight", ["recipes", "ready"]),
    ("README.md", r"\*\*(\d+) presets\*\* \| (\d+) camera motions, (\d+) effects and (\d+) apps", ["presets", "motions", "effects", "apps"]),
    ("README.md", r"Pick a shot by name: (\d+) presets", ["presets"]),
    ("README.md", r"<sub>(\d+) presets, as pictures", ["presets"]),
    ("README.md", r"(\d+) presets, (\d+) templates, (\d+) film looks, (\d+) FX tools and (\d+) worked examples: (\d+) pictures in all",
     ["gallery_presets", "templates", "looks", "fx", "examples", "pictures"]),
    ("README.md", r"runs from its inputs alone \((\d+)\)", ["ready"]),
    ("README.md", r"MiniMax H3's canvas rules \((\d+)\)", ["needs-glue"]),
    ("README.md", r"didn't pass the GPU test \((\d+)\)", ["untested"]),
    ("pyproject.toml", r"(\d+) ComfyUI recipes \((\d+) GPU-tested and ready to run\)", ["recipes", "ready"]),
    (".claude-plugin/plugin.json", r"(\d+) recipes \((\d+) GPU-tested and ready to run\)", ["recipes", "ready"]),
    ("assets/banner.html", r"<span>(\d+) recipes</span>", ["recipes"]),
    ("assets/banner.html", r"<span>(\d+) presets</span>", ["presets"]),
    ("docs/index.html", r"<b>(\d+)</b><span>recipes</span>", ["recipes"]),
    ("docs/index.html", r"<b>(\d+)</b><span>shots and effects</span>", ["presets"]),
    ("docs/index.html", r"one of (\d+) shots", ["presets"]),
    ("docs/index.html", r"from (\d+) presets\.", ["presets"]),
    ("docs/diagrams/harness-flow.html", r"(\d+) graphs · (\d+) ready", ["recipes", "ready"]),
    ("docs/diagrams/harness-flow.svg", r"(\d+) graphs · (\d+) ready", ["recipes", "ready"]),
    ("site/duet/main.tsx", r"(\d+) ready, GPU-tested recipes", ["ready"]),
    ("site/duet/main.tsx", r"(\d+) presets: camera moves", ["presets"]),
    (SHIPPED_JS, r"(\d+) ready, GPU-tested recipes", ["ready"]),
    (SHIPPED_JS, r"(\d+) presets: camera moves", ["presets"]),
    ("site/connect/scenes.tsx", r'"ready": (\d+), "token"', ["ready"]),
    ("docs/connect/assets/index-*.js", r'"ready": (\d+), "token"', ["ready"]),
]


def dump(obj, indent=1, ascii=False) -> str:
    return json.dumps(obj, indent=indent, ensure_ascii=ascii)


def load_cards() -> dict[str, dict]:
    cards = {}
    for p in sorted((ROOT / "recipes").glob("*/recipe.json")):
        c = json.loads(p.read_text(encoding="utf-8"))
        if c["id"] != p.parent.name:
            sys.exit(f"{p}: id {c['id']!r} doesn't match its folder")
        cards[c["id"]] = c
    return cards


def index_json(cards: dict[str, dict]) -> str:
    pins = Counter((c["tested"]["comfyui"], c["tested"]["commit"]) for c in cards.values())
    (version, commit), _ = pins.most_common(1)[0]
    rows = [
        {
            "id": c["id"],
            "title": c["title"],
            "does": c["does"],
            "status": c["status"],
            "vramGb": c["needs"]["vramGb"],
            "diskGb": c["needs"]["diskGb"],
            "licence": c["licence"],
            "inputs": sorted(c["inputs"]),
        }
        for c in cards.values()
    ]
    return dump({"comfyui": {"version": version, "commit": commit}, "recipes": rows}) + "\n"


def with_ready(items: list[dict], cards: dict[str, dict]) -> list[dict]:
    for p in items:
        if p.get("recipe") in cards:
            p["ready"] = cards[p["recipe"]]["status"] == "ready"
    return items


def counts(cards: dict, presets: dict, g: dict) -> dict[str, int]:
    status = Counter(c["status"] for c in cards.values())
    n = {"recipes": len(cards), "ready": status["ready"], "needs-glue": status["needs-glue"], "untested": status["untested"]}
    n.update({k: len(v) for k, v in presets.items()})
    n["presets"] = sum(len(v) for v in presets.values())
    n.update(gallery_presets=len(g["presets"]), templates=len(g["templates"]), looks=len(g["looks"]), fx=len(g["fx"]),
             examples=sum(1 for p in g["presets"] if any(e["output"] for e in p["examples"])),
             pictures=sum(1 for _ in (ROOT / G).rglob("*.webp")))
    return n


def apply_claims(texts: dict[Path, str], n: dict[str, int]) -> list[str]:
    errors = []
    for pattern_path, pattern, keys in CLAIMS:
        paths = sorted(ROOT.glob(pattern_path))
        if not paths:
            errors.append(f"{pattern_path}: no such file")
        for path in paths:
            text = texts.get(path) or path.read_text(encoding="utf-8")

            def fill(m: re.Match) -> str:
                out, last = [], m.start()
                for i, key in enumerate(keys, 1):
                    out += [m.string[last:m.start(i)], str(n[key])]
                    last = m.end(i)
                return "".join(out) + m.string[last:m.end()]

            new, hits = re.subn(pattern, fill, text)
            if not hits:
                errors.append(f"{path.relative_to(ROOT)}: no longer says /{pattern}/; update CLAIMS in scripts/sync.py")
            texts[path] = new
    return errors


def outputs() -> tuple[dict[Path, str], list[str]]:
    cards = load_cards()
    texts: dict[Path, str] = {ROOT / "recipes" / "index.json": index_json(cards)}
    presets = {}
    for kind in KINDS:
        path = ROOT / "presets" / f"{kind}.json"
        presets[kind] = with_ready(json.loads(path.read_text(encoding="utf-8")), cards)
        texts[path] = dump(presets[kind]) + "\n"
    gpath = ROOT / G / "gallery.json"
    g = json.loads(gpath.read_text(encoding="utf-8"))
    with_ready(g["presets"], cards)
    texts[gpath] = dump(g, ascii=True)
    texts[ROOT / "GALLERY.md"] = render_gallery_md(g)
    errors = apply_claims(texts, counts(cards, presets, g))
    return texts, errors


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="change nothing; exit 1 if anything is out of date")
    args = ap.parse_args(argv)
    texts, errors = outputs()
    stale = [p for p, t in texts.items() if not p.is_file() or p.read_text(encoding="utf-8") != t]
    for e in errors:
        print("error:", e)
    if args.check:
        for p in stale:
            print("out of date:", p.relative_to(ROOT))
        if stale:
            print("Run: python3 scripts/sync.py")
        return 1 if stale or errors else 0
    for p in stale:
        p.write_text(texts[p], encoding="utf-8")
        print("wrote", p.relative_to(ROOT))
    return 1 if errors else 0



def img(src: str, alt: str, width: int) -> str:
    return f'<img src="{G}{src}" alt="{html.escape(alt, quote=True)}" width="{width}">'


def grid(cells: list[str], cols: int) -> str:
    rows = [cells[i:i + cols] for i in range(0, len(cells), cols)]
    out = ["<table>"]
    for r in rows:
        out.append("<tr>" + "".join(f'<td align="center" valign="top" width="{100 // cols}%">{c}</td>' for c in r) + "</tr>")
    out.append("</table>")
    return "\n".join(out)


def preset_cell(p: dict) -> str:
    pic = img(p.get("loop") or p["thumb"], f'{p["name"]}: {p["description"] or p["category"]}', 200)
    tag = "" if p["ready"] else " <sub>(needs glue)</sub>"
    return f'{pic}<br><b>{html.escape(p["name"])}</b>{tag}<br><sub><code>{p["id"]}</code></sub>'


def render_gallery_md(g: dict) -> str:
    presets = g["presets"]
    kinds = {k: [p for p in presets if p["kind"] == k] for k in ("motions", "effects", "apps", "fx")}
    n_pics = sum(1 for _ in (ROOT / "docs/gallery").rglob("*.webp"))

    L: list[str] = []
    L.append('<p align="center"><img src="docs/banner.png" alt="Do It Comfy" width="100%"></p>\n')
    L.append("# What you can make\n")
    L.append('<p align="center"><code>(ﾉ◕ヮ◕)ﾉ✧  one picture in, a whole launch out  ✧ヽ(◕ヮ◕ヽ)</code></p>\n')
    L.append(
        "Every picture on this page is a real render: Fuobe made each preview on ComfyUI, on one GPU, "
        "and the harness ships the same graphs. Ask your agent for any of them by name.\n")
    L.append("```text\n> turn this photo into a 5 s clip, slow dolly in\n"
             "  run(preset: \"motion-dolly-in\", inputs: {image: \"me.jpg\", duration: 5})\n```\n")
    L.append(f"{len(kinds['motions'])} camera motions · {len(kinds['effects'])} effects · "
             f"{len(kinds['apps'])} apps · {len(g['templates'])} templates · {len(g['looks'])} film looks · "
             f"{len(g['fx'])} FX tools · {n_pics} pictures in all.\n")
    L.append("Jump to: [Reels](#reels) · [Camera motions](#camera-motions) · [Effects](#effects) · "
             "[Apps](#apps) · [Before and after](#before-and-after) · [FX tools](#fx-tools) · "
             "[Film looks](#film-looks) · [Templates](#templates) · [Stills](#stills)\n")
    L.append("> Moving tiles are short loops of the preset's own clip. A preset marked *needs glue* uses a "
             "recipe the harness can't fill in alone yet; see the README. To watch an agent make these, see "
             "[Watch it work](README.md#watch).\n")

    L.append("## Reels\n")
    L.append(grid([img(s["src"], f'Showcase reel: {s["id"]}', 420) + f'<br><b>{s["id"].replace("-", " ").title()}</b>'
                   for s in g["showcases"]], 2))

    for title, key, blurb in (
        ("Camera motions", "motions", "One still in, a moving shot out. The motion is a tuned prompt on Wan 2.2 image-to-video."),
        ("Effects", "effects", "Transformations, transitions and grades, each a tuned prompt on a video recipe."),
        ("Apps", "apps", "One-job tools: swaps, try-ons, product shots, restoration, 3D. Most run on Qwen-Image edit."),
    ):
        items = sorted(kinds[key], key=lambda p: ("loop" not in p, p["name"]))
        L.append(f"\n## {title}\n\n{blurb}\n")
        L.append(grid([preset_cell(p) for p in items], 4))

    L.append("\n## Before and after\n\nWorked examples: what went in, and what came out.\n")
    rows = []
    for p in presets:
        for ex in p["examples"][:1]:
            if not ex["output"] or not ex["inputs"]:
                continue
            ins = " ".join(img(i["src"], f'{p["name"]} input: {i["role"]}', 150) for i in ex["inputs"])
            rows.append(f'<tr><td><b>{html.escape(p["name"])}</b><br><sub><code>{p["id"]}</code></sub></td>'
                        f'<td>{ins}</td><td>{img(ex["output"], p["name"] + " result", 200)}</td></tr>')
    for m in g["more"]:
        for ex in m.get("examples", [])[:1]:
            if not ex["output"]:
                continue
            ins = " ".join(img(i["src"], f'{m["name"]} input: {i["role"]}', 150) for i in ex["inputs"])
            rows.append(f'<tr><td><b>{html.escape(m["name"])}</b></td><td>{ins}</td>'
                        f'<td>{img(ex["output"], m["name"] + " result", 200)}</td></tr>')
    L.append("<table>\n<tr><th>Preset</th><th>In</th><th>Out</th></tr>\n" + "\n".join(rows) + "\n</table>")

    L.append("\n## FX tools\n\nCharacter swaps, motion transfer, green screen, depth, inpainting and more.\n")
    L.append(grid([img(f["before"], f'{f["name"]} before', 200) + " " + img(f["after"], f'{f["name"]} after', 200)
                   + f'<br><b>{html.escape(f["name"])}</b>' for f in g["fx"] if "before" in f and "after" in f], 2))

    L.append("\n## Film looks\n\nThirty film stocks and camera looks for still images.\n")
    L.append(grid([img(x["src"], f'Film look: {x["name"]}', 160) + f'<br><sub>{html.escape(x["name"])}</sub>'
                   for x in g["looks"]], 6))

    L.append("\n## Templates\n")
    groups: dict[str, list] = {}
    for t in g["templates"]:
        groups.setdefault(t["group"], []).append(t)
    for grp, items in groups.items():
        L.append(f"\n### {grp.replace('-', ' ').title()}\n")
        L.append(grid([img(t["src"], t["name"], 150) + f'<br><sub>{html.escape(t["name"])}</sub>' for t in items], 6))

    L.append("\n## Stills\n")
    stills = [m for m in g["more"] if "src" in m]
    L.append(grid([img(m["src"], m["name"], 200) + f'<br><sub>{html.escape(m["name"])}</sub>' for m in stills], 4))
    if g["liveEdit"]:
        L.append("\n### Live edit, step by step\n")
        L.append(grid([img(s, f"Live edit step {i}", 150) for i, s in enumerate(g["liveEdit"])], 6))

    L.append("\n---\n\nPreviews by [Fuobe](https://github.com/workingprototype/Fuobe), MIT licensed; resized for this "
             "repo by `scripts/build_gallery.py`. The models behind each preset have their own licences: "
             "`describe` shows them before you run anything.\n")
    return "\n".join(L) + "\n"



if __name__ == "__main__":
    sys.exit(main())
