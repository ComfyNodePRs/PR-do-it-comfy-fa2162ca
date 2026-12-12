"""Build the harness's recipe cards and presets from a Fuobe checkout.

    python scripts/import_fuobe.py /path/to/Fuobe [--catalog build/catalog.json]

Reads workflows/comfyui/manifest.json (284 GPU-tested ComfyUI graphs with named inputs) and writes:

    recipes/<id>/recipe.json   the card an agent reads: inputs as JSON Schema, needs, licence, test status
    recipes/<id>/workflow.json the ComfyUI API graph, unchanged
    recipes/index.json         one line per card, for fast search
    presets/*.json             motions, effects and apps (only with --catalog, made by scripts/dump_catalog.mjs)

A card is "ready" when Fuobe's GPU check passed and the graph runs from its inputs alone. The rest are shipped as
"needs-glue" (Fuobe rewrites the graph in code before it runs) or "untested", and the harness refuses to run them.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Loader classes whose bound input is a file in ComfyUI's input folder, and the kind of file it is.
MEDIA_LOADERS = {
    "LoadImage": "image",
    "LoadImageMask": "image",
    "LoadImageFuobeLive": "image",
    "LoadVideo": "video",
    "VHS_LoadVideo": "video",
    "VHS_LoadVideoFFmpeg": "video",
    "LoadAudio": "audio",
    "VHS_LoadAudioUpload": "audio",
    "Load3D": "model3d",
    "Hi3DLoadMesh": "model3d",
    "OpenH3LoadRefinedLatent": "file",
}

# Plain-words descriptions for the inputs that recur across recipes.
DESCRIBE = {
    "prompt": "What to make, in words. Describe subject, action, setting, light and camera.",
    "negativePrompt": "What to keep out of the result.",
    "seed": "Random seed. Same seed and inputs give the same result. Left out, the harness picks one.",
    "steps": "Sampling steps. More is slower; the default is what the recipe was tested with.",
    "cfg": "Prompt strength (classifier-free guidance).",
    "width": "Output width in pixels. Prefer aspect_ratio and resolution.",
    "height": "Output height in pixels. Prefer aspect_ratio and resolution.",
    "frames": "Number of frames. Prefer duration (seconds).",
    "fps": "Frames per second.",
    "duration": "Length in seconds.",
    "shift": "Sampling shift (flow models).",
    "guidance": "Distilled guidance strength.",
    "loraStrength": "Strength of the LoRA the recipe loads.",
    "image": "The input picture.",
    "image2": "A second picture.",
    "image3": "A third picture.",
    "image4": "A fourth picture.",
    "endImage": "The last frame the clip should land on.",
    "mask": "A black and white mask: white is the area to change.",
    "video": "The input clip.",
    "video2": "A second clip.",
    "audio": "The input sound.",
    "startTime": "Where to start in the clip, in seconds.",
    "maskPrompt": "What to select, in words.",
    "maskGrow": "Grow the mask by this many pixels.",
    "denoise": "How much to change the input (0 keeps it, 1 redraws it).",
    "strength": "Effect strength.",
    "scale": "Scale factor.",
    "tags": "Style tags for the music.",
    "lyrics": "Song lyrics.",
    "language": "Language.",
    "padLeft": "Pixels to add on the left.",
    "padTop": "Pixels to add on top.",
    "padRight": "Pixels to add on the right.",
    "padBottom": "Pixels to add on the bottom.",
}

# Inputs the harness fills itself and an agent never sets.
INTERNAL = {"filenamePrefix", "latentPrefix"}

# Inputs every caller of a recipe has to give (media are always required: their loaders have no default file).
ALWAYS_REQUIRED = {"prompt"}

LICENCE_NOTES = {
    "minimax-h3": "MiniMax H3 Community License: not licensed for use in the US, EU, UK or South Korea.",
}


def schema_type(value, name: str) -> str:
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    # A link or nothing: guess from the name.
    if name in {"seed", "steps", "frames", "width", "height"} or name.endswith(("Frames", "Width", "Height")):
        return "integer"
    if name in {"cfg", "shift", "guidance", "denoise", "strength", "duration", "startTime", "fps"}:
        return "number"
    return "string"


def describe_input(name: str, targets, wf: dict) -> str:
    if name in DESCRIBE:
        return DESCRIBE[name]
    m = re.match(r"^(image|video|audio)(\d+)$", name)
    if m:
        return f"{m.group(1).capitalize()} number {m.group(2)}."
    node = wf.get(targets[0]["node"], {})
    cls = node.get("class_type", "?")
    title = (node.get("_meta") or {}).get("title")
    where = f"{title} ({cls})" if title and title != cls else cls
    return f"Sets {targets[0]['input']} on {where}."


def build_card(w: dict, wf: dict, glue: bool, comfy: dict) -> dict:
    inputs: dict = {}
    bind: dict = {}
    defaults = w.get("defaults") or {}
    limits = w.get("limits") or {}
    media_kinds: dict = {}
    for name, targets in (w.get("bindings") or {}).items():
        bind[name] = [[t["node"], t["input"]] for t in targets]
        if name in INTERNAL:
            continue
        first = wf.get(targets[0]["node"])
        current = first["inputs"].get(targets[0]["input"]) if first else None
        if isinstance(current, list):
            current = None
        media = MEDIA_LOADERS.get(first["class_type"]) if first else None
        spec: dict = {}
        if media:
            spec = {"type": "string", "media": media, "description": describe_input(name, targets, wf)}
            media_kinds[name] = media
        else:
            default = defaults.get(name, current)
            spec = {"type": schema_type(default, name), "description": describe_input(name, targets, wf)}
            if name == "prompt" and default:
                spec["examples"] = [default]  # the graph's sample prompt: an example, not a default
            elif default is not None and name not in {"seed"}:
                spec["default"] = default
        if name == "width" and "maxWidth" in limits:
            spec["maximum"] = limits["maxWidth"]
        if name == "height" and "maxHeight" in limits:
            spec["maximum"] = limits["maxHeight"]
        if name in {"width", "height"} and "dimensionMultiple" in limits:
            spec["multipleOf"] = limits["dimensionMultiple"]
        if name == "frames" and "maxFrames" in limits:
            spec["maximum"] = limits["maxFrames"]
        if name == "duration" and "maxDurationSec" in limits:
            spec["maximum"] = limits["maxDurationSec"]
        if name == "seed":
            spec["minimum"] = 0
        inputs[name] = spec

    # Inputs the harness turns into bound values (compose.py).
    if "width" in bind and "height" in bind:
        inputs["aspect_ratio"] = {
            "type": "string",
            "description": 'Shape of the result, like "16:9", "9:16", "1:1" or "auto" (the input picture\'s shape). Sets width and height.',
        }
        inputs["resolution"] = {
            "type": "string",
            "description": 'Size tier: "480p", "720p", "1080p" (short side) or "1K", "2K" (area). Left out, the tested size is kept.',
        }
    if "frames" in bind and "duration" not in bind:
        spec = {"type": "number", "description": "Length in seconds. Sets frames for you.", "exclusiveMinimum": 0}
        if "maxDurationSec" in limits:
            spec["maximum"] = limits["maxDurationSec"]
        inputs["duration"] = spec

    required = sorted(n for n in inputs if n in media_kinds or n in ALWAYS_REQUIRED)

    models = [
        {k: m[k] for k in ("file", "folder", "url", "sizeGb", "optional") if k in m}
        for m in w.get("models") or []
    ]
    if w.get("validated") and not glue:
        status = "ready"
    elif glue:
        status = "needs-glue"
    else:
        status = "untested"
    licence = w.get("license")
    notes = []
    for key, note in LICENCE_NOTES.items():
        if key in w["id"]:
            notes.append(note)
    card = {
        "id": w["id"],
        "title": w["title"],
        "does": w["capability"],
        "status": status,
        "inputs": inputs,
        "required": required,
        "outputs": [{k: o[k] for k in ("node", "kind", "role") if k in o} for o in w.get("outputs") or []],
        "needs": {
            "vramGb": w.get("vramGb"),
            "diskGb": round(sum(m.get("sizeGb") or 0 for m in w.get("models") or [] if not m.get("optional")), 1),
            "models": models,
            "nodePacks": w.get("customNodes") or [],
            "autoDownloads": w.get("autoDownloads") or [],
        },
        "licence": licence,
        "tested": {"comfyui": comfy.get("version"), "commit": comfy.get("commit"), "passed": bool(w.get("validated"))},
        "source": w.get("source"),
        "notes": " ".join(filter(None, [w.get("notes"), *notes])) or None,
        # Machine fields: how inputs reach the graph.
        "bind": bind,
        "defaults": defaults,
        "limits": limits,
    }
    if w.get("sizes"):
        card["sizes"] = w["sizes"]
    if w.get("worker"):
        card["worker"] = w["worker"]
    if w.get("validationError"):
        card["validationError"] = w["validationError"]
    return card


# Fuobe files that only look workflows up by id (variant tables, speed tiers, GPU tiers, setup lists, test mocks):
# naming a workflow there does not change its graph.
LOOKUP_ONLY = {
    "src/lib/comfy-variants.ts",
    "src/lib/qwen21-speed.ts",
    "src/lib/qwen-edit-speed.ts",
    "src/lib/gpu/h3-tier.ts",
    "src/lib/own-setup.ts",
    "src/lib/ai-setup/first-picture.ts",
    "src/lib/comfy-prompts.ts",
    "src/server/providers/mock.ts",
}

# Fuobe-only node classes: graphs with them run only inside Fuobe.
FUOBE_ONLY_CLASSES = {"LoadImageFuobeLive"}


def is_h3_video(wid: str) -> bool:
    # MiniMax H3 video graphs take H3's own canvas, frame grid and prompt format (Fuobe's h3-prompt.ts).
    return (wid.startswith("minimax-h3-") and not wid.startswith("minimax-h3-image-")) or wid == "video-h3-t2v-2k"


def find_glue(fuobe: Path, manifest: dict) -> set:
    """Workflows Fuobe rewrites in code before they run: named in a graph-building module, expanded per run,
    MiniMax H3 video graphs, or graphs with Fuobe-only nodes."""
    text = []
    for root, _, files in os.walk(fuobe / "src"):
        if f"{os.sep}catalog" in root:
            continue
        for f in files:
            path = Path(root, f)
            rel = path.relative_to(fuobe).as_posix()
            if f.endswith((".ts", ".tsx")) and ".test." not in f and rel not in LOOKUP_ONLY:
                text.append(path.read_text(errors="ignore"))
    blob = "\n".join(text)
    src = fuobe / "workflows" / "comfyui"
    glue = set()
    for w in manifest["workflows"]:
        wid = w["id"]
        classes = {n.get("class_type") for n in json.loads((src / w["file"]).read_text()).values()}
        if (
            w.get("expand")
            or w.get("runtimeNodes")
            or is_h3_video(wid)
            or classes & FUOBE_ONLY_CLASSES
            or f'"{wid}"' in blob
            or f"'{wid}'" in blob
            or f"`{wid}" in blob
        ):
            glue.add(wid)
    return glue


def build_presets(catalog: dict, cards: dict) -> dict:
    routes = {}
    for model in catalog["MODELS"]:
        for r in model.get("routes") or []:
            if r.get("provider") == "comfyui" and not r.get("chained"):
                routes[(model["id"], r["op"])] = r["endpoint"]
    out = {}
    for kind, key in (("motions", "MOTIONS"), ("effects", "EFFECTS"), ("apps", "APPS")):
        items = []
        for p in catalog[key]:
            route = p.get("open") or {}
            recipe = routes.get((route.get("modelId"), route.get("op")))
            if not recipe or recipe not in cards:
                continue
            settings = {k: v for k, v in (route.get("params") or {}).items() if isinstance(v, (str, int, float, bool))}
            items.append(
                {
                    "id": p["id"],
                    "name": p["name"],
                    "category": p.get("category"),
                    "description": p.get("description"),
                    "recipe": recipe,
                    "ready": cards[recipe]["status"] == "ready",
                    "prompt": p.get("promptTemplate"),
                    "userPrompt": p.get("userPrompt", "optional"),
                    "inputs": [
                        {k: i[k] for k in ("key", "label", "accept", "required", "hint") if k in i}
                        for i in p.get("inputs") or []
                    ],
                    "settings": settings,
                }
            )
        out[kind] = items
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fuobe", type=Path)
    ap.add_argument("--catalog", type=Path, help="JSON from scripts/dump_catalog.mjs, for presets")
    args = ap.parse_args()
    src = args.fuobe / "workflows" / "comfyui"
    manifest = json.loads((src / "manifest.json").read_text())
    comfy = {"version": "0.42.0", "commit": manifest.get("comfyuiCommit")}
    glue = find_glue(args.fuobe, manifest)

    out = ROOT / "recipes"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    cards = {}
    index = []
    for w in manifest["workflows"]:
        wf = json.loads((src / w["file"]).read_text())
        card = build_card(w, wf, w["id"] in glue, comfy)
        cards[w["id"]] = card
        d = out / w["id"]
        d.mkdir()
        (d / "recipe.json").write_text(json.dumps(card, indent=2, ensure_ascii=False) + "\n")
        (d / "workflow.json").write_text(json.dumps(wf, indent=1, ensure_ascii=False) + "\n")
        index.append(
            {
                "id": card["id"],
                "title": card["title"],
                "does": card["does"],
                "status": card["status"],
                "vramGb": card["needs"]["vramGb"],
                "diskGb": card["needs"]["diskGb"],
                "licence": card["licence"],
                "inputs": sorted(card["inputs"]),
            }
        )
    (out / "index.json").write_text(json.dumps({"comfyui": comfy, "recipes": index}, indent=1, ensure_ascii=False) + "\n")
    # The docs site's recipe browser (GitHub Pages serves docs/ only).
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    slim = [{k: r[k] for k in ("id", "title", "does", "status", "vramGb", "diskGb", "licence")} for r in index]
    (docs / "recipes.json").write_text(json.dumps(slim, separators=(",", ":"), ensure_ascii=False) + "\n")

    ready = sum(1 for c in cards.values() if c["status"] == "ready")
    print(f"{len(cards)} recipes, {ready} ready, {len(glue)} need glue")

    if args.catalog:
        presets = build_presets(json.loads(args.catalog.read_text()), cards)
        pdir = ROOT / "presets"
        pdir.mkdir(exist_ok=True)
        for kind, items in presets.items():
            (pdir / f"{kind}.json").write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n")
            print(f"{kind}: {len(items)} presets, {sum(i['ready'] for i in items)} on ready recipes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
