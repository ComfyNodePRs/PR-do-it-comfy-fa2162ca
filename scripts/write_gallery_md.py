#!/usr/bin/env python3
"""Write GALLERY.md from docs/gallery/gallery.json (see build_gallery.py)."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
G = "docs/gallery/"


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


def main() -> None:
    g = json.loads((ROOT / "docs/gallery/gallery.json").read_text())
    presets = g["presets"]
    kinds = {k: [p for p in presets if p["kind"] == k] for k in ("motions", "effects", "apps", "fx")}
    n_pics = sum(1 for _ in (ROOT / "docs/gallery").rglob("*.webp"))

    L: list[str] = []
    L.append('<p align="center"><img src="docs/banner.png" alt="Harness for ComfyUI" width="100%"></p>\n')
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
    (ROOT / "GALLERY.md").write_text("\n".join(L) + "\n")
    print(f"GALLERY.md: {len(presets)} presets, {len(rows)} before/after rows")


if __name__ == "__main__":
    main()
