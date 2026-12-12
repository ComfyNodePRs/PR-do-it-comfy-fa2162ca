"""Turn a recipe card plus an agent's inputs into a ComfyUI API graph.

The sizing, frame and binding rules are ported from Fuobe's src/lib/comfy.ts (MIT), so a recipe renders the same canvas
and frame count here as it did when it was tested on a GPU.
"""

from __future__ import annotations

import copy
import math
import random
import re
from dataclasses import dataclass, field

RES_SHORT_SIDE = {"360p": 360, "480p": 480, "540p": 544, "580p": 576, "720p": 720, "768p": 768, "1080p": 1088}
RES_AREA = {"0.5K": 512 * 512, "1K": 1024 * 1024, "1MP": 1024 * 1024, "1.5K": 1536 * 1536, "2K": 2048 * 2048, "4K": 4096 * 4096}
RATIO_TOLERANCE = 0.01
MAX_TEXT = 20_000
MODEL_LOADERS = {"UNETLoader", "CheckpointLoaderSimple", "UnetLoaderGGUF", "ImageOnlyCheckpointLoader"}

# A file the harness put in ComfyUI's input folder: a bare name, nothing that walks out of the folder.
MEDIA_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ ()-]{0,200}\.[A-Za-z0-9]{1,8}$")


class ComposeError(ValueError):
    """The inputs can't make a run of this recipe. The message says what to change."""


@dataclass
class Composed:
    workflow: dict
    values: dict
    notes: list[str] = field(default_factory=list)
    crop: dict | None = None


def parse_ratio(ar: str | None) -> float | None:
    if not ar:
        return None
    m = re.match(r"^(\d+(?:\.\d+)?)[:x/](\d+(?:\.\d+)?)$", str(ar).strip())
    if not m or float(m.group(2)) == 0:
        return None
    return float(m.group(1)) / float(m.group(2))


def js_round(v: float) -> int:
    # Math.round: halves go up (Python's round() goes to even).
    return math.floor(v + 0.5)


def round_to(v: float, m: int) -> int:
    return max(m, js_round(v / m) * m)


def compute_dimensions(aspect_ratio, resolution, defaults, multiple=16):
    dw = float(defaults.get("width") or 1024)
    dh = float(defaults.get("height") or 1024)
    ratio = parse_ratio(aspect_ratio) or dw / dh
    if resolution in RES_SHORT_SIDE:
        short = RES_SHORT_SIDE[resolution]
        if ratio >= 1:
            return {"width": round_to(short * ratio, multiple), "height": round_to(short, multiple)}
        return {"width": round_to(short, multiple), "height": round_to(short / ratio, multiple)}
    area = RES_AREA.get(resolution) or dw * dh
    height = math.sqrt(area / ratio)
    return {"width": round_to(height * ratio, multiple), "height": round_to(height, multiple)}


def _gap(a: float, b: float) -> float:
    return abs(math.log(a / b))


def crop_to_ratio(width, height, ratio):
    if not (width > 0 and height > 0 and ratio > 0) or _gap(width / height, ratio) <= math.log(1 + RATIO_TOLERANCE):
        return None
    if width / height > ratio:
        return {"width": min(width, js_round(height * ratio)), "height": height}
    return {"width": width, "height": min(height, js_round(width / ratio))}


def _nearest_tier(tiers: dict, area: float):
    best, gap = None, math.inf
    for sizes in tiers.values():
        if not sizes:
            continue
        mean = sum(w * h for w, h in sizes) / len(sizes)
        g = _gap(mean, area)
        if g < gap:
            best, gap = sizes, g
    return best


def trained_dimensions(sizes, ratio, resolution, defaults, multiple=16):
    if not sizes or not (ratio and ratio > 0):
        return None
    area = RES_AREA.get(resolution) or defaults["width"] * defaults["height"]
    tiers = sizes.get("tiers") or None
    if tiers:
        lst = tiers.get(resolution) if resolution and tiers.get(resolution) else _nearest_tier(tiers, area)
        if not lst:
            return None
        best = lst[0]
        for s in lst:
            if _gap(s[0] / s[1], ratio) < _gap(best[0] / best[1], ratio):
                best = s
        return {"width": best[0], "height": best[1]}
    max_area = sizes["maxMegapixels"] * 1e6 if sizes.get("maxMegapixels") else math.inf
    changed = area > max_area
    w = math.sqrt(min(area, max_area) * ratio)
    h = math.sqrt(min(area, max_area) / ratio)
    min_side, max_side = sizes.get("minSide"), sizes.get("maxSide")
    if min_side and min(w, h) < min_side:
        k = min_side / min(w, h)
        w, h, changed = w * k, h * k, True
    if max_side and max(w, h) > max_side:
        k = max_side / max(w, h)
        w, h, changed = w * k, h * k, True
    if min_side and min(w, h) < min_side:
        if w < h:
            w = min_side
        else:
            h = min_side
    if not changed:
        return None
    width, height = round_to(w, multiple), round_to(h, multiple)
    if min_side:
        width, height = [math.ceil(min_side / multiple) * multiple if v < min_side else v for v in (width, height)]
    if max_side:
        width, height = [max(multiple, math.floor(max_side / multiple) * multiple) if v > max_side else v for v in (width, height)]
    return {"width": width, "height": height}


def workflow_canvas(card: dict, aspect_ratio, resolution):
    d = card.get("defaults") or {}
    defaults = {"width": float(d.get("width") or 1024), "height": float(d.get("height") or 1024)}
    limits = card.get("limits") or {}
    multiple = int(limits.get("dimensionMultiple") or 16)
    asked = parse_ratio(aspect_ratio)
    trained = trained_dimensions(card.get("sizes"), asked or defaults["width"] / defaults["height"], resolution, defaults, multiple)
    dims = trained or compute_dimensions(aspect_ratio, resolution, defaults, multiple)
    max_w = float(limits.get("maxWidth") or math.inf)
    max_h = float(limits.get("maxHeight") or math.inf)
    k = min(1, max_w / dims["width"], max_h / dims["height"])
    width = max(multiple, math.floor(dims["width"] * k / multiple) * multiple)
    height = max(multiple, math.floor(dims["height"] * k / multiple) * multiple)
    crop = crop_to_ratio(width, height, asked) if trained and asked else None
    return {"width": width, "height": height, **({"crop": crop} if crop else {})}


def compute_frames(duration_sec: float, fps: float, step: int = 4, max_frames: int | None = None) -> int:
    """Frame count for a duration: Wan and Hunyuan want 4n+1, LTX wants 8n+1."""
    frames = js_round(duration_sec * fps / step) * step + 1
    if max_frames:
        while frames > max_frames:
            frames -= step
    return max(step + 1, frames)


def random_seed() -> int:
    return random.randrange(0, 2**48)


def apply_bindings(wf: dict, bind: dict, values: dict) -> tuple[dict, list[str]]:
    out = copy.deepcopy(wf)
    missing = []
    for key, value in values.items():
        if value is None or key not in bind:
            continue
        for node_id, inp in bind[key]:
            node = out.get(node_id)
            if not node:
                missing.append(f"{key} -> node {node_id}")
                continue
            node["inputs"][inp] = value
    _start_in_seconds(out)
    return out, missing


def _start_in_seconds(wf: dict) -> None:
    """The ffmpeg video loader starts at a time, not a frame: a bound start frame becomes start_time."""
    for nid, n in wf.items():
        if n.get("class_type") != "VHS_LoadVideoFFmpeg" or "skip_first_frames" not in n["inputs"]:
            continue
        frames = float(n["inputs"].pop("skip_first_frames") or 0)
        fps = n["inputs"].get("force_rate")
        if not frames:
            continue
        if not isinstance(fps, (int, float)) or not fps > 0:
            raise ComposeError(f"Video loader {nid}: a start frame needs a set frame rate")
        n["inputs"]["start_time"] = round(frames / fps, 4)


def inject_loras(wf: dict, loras: list[dict]) -> dict:
    """Insert LoraLoaderModelOnly after every diffusion model loader (or only the high/low-noise expert a LoRA targets)."""
    own = {n["inputs"].get("lora_name") for n in wf.values() if str(n.get("class_type", "")).startswith("LoraLoader")}
    loras = [l for l in loras if l["file"] not in own]
    if not loras:
        return wf
    out = copy.deepcopy(wf)
    loaders = [(i, n) for i, n in out.items() if n.get("class_type") in MODEL_LOADERS]
    if not loaders:
        raise ComposeError("This recipe loads its model its own way, so it can't take LoRAs")
    next_id = max([1000] + [int(k.split(":")[-1]) for k in out if k.split(":")[-1].isdigit()]) + 1
    for loader_id, loader in loaders:
        name = str(loader["inputs"].get("unet_name") or loader["inputs"].get("ckpt_name") or "")
        expert = "high" if re.search(r"high[_-]?noise", name, re.I) else "low" if re.search(r"low[_-]?noise", name, re.I) else "both"
        applicable = [l for l in loras if l.get("target", "both") in ("both", None) or expert == "both" or l.get("target") == expert]
        if not applicable:
            continue
        upstream = [loader_id, 0]
        chain = []
        for lora in applicable:
            nid = str(next_id)
            next_id += 1
            out[nid] = {
                "class_type": "LoraLoaderModelOnly",
                "inputs": {"model": upstream, "lora_name": lora["file"], "strength_model": lora.get("strength", 1)},
                "_meta": {"title": f"LoRA {lora['file']}"},
            }
            chain.append(nid)
            upstream = [nid, 0]
        for nid, node in out.items():
            if nid in chain:
                continue
            for k, v in node["inputs"].items():
                if isinstance(v, list) and len(v) == 2 and v[0] == loader_id and v[1] == 0:
                    node["inputs"][k] = upstream
    return out


# ---------------------------------------------------------------------------------------------------------------------
# Input checks


def _check_value(name: str, spec: dict, value, notes: list[str]):
    t = spec.get("type", "string")
    if spec.get("media"):
        if not isinstance(value, str) or not MEDIA_NAME.match(value) or ".." in value:
            raise ComposeError(f"{name}: give a file uploaded with the run (a bare file name like photo.png), not a path or URL")
        return value
    if t == "boolean":
        if isinstance(value, bool):
            return value
        if value in ("true", "false"):
            return value == "true"
        raise ComposeError(f"{name}: expected true or false")
    if t in ("integer", "number"):
        if isinstance(value, bool):
            raise ComposeError(f"{name}: expected a number")
        if isinstance(value, str):
            try:
                value = float(value)
            except ValueError:
                raise ComposeError(f"{name}: expected a number, got {value!r}") from None
        if not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ComposeError(f"{name}: expected a number")
        if t == "integer":
            if value != int(value):
                raise ComposeError(f"{name}: expected a whole number")
            value = int(value)
        if "minimum" in spec and value < spec["minimum"]:
            raise ComposeError(f"{name}: at least {spec['minimum']}")
        if "exclusiveMinimum" in spec and value <= spec["exclusiveMinimum"]:
            raise ComposeError(f"{name}: more than {spec['exclusiveMinimum']}")
        if "maximum" in spec and value > spec["maximum"]:
            raise ComposeError(f"{name}: at most {spec['maximum']} for this recipe")
        if spec.get("multipleOf") and value % spec["multipleOf"]:
            m = spec["multipleOf"]
            rounded = round_to(value, m)
            notes.append(f"{name} rounded from {value} to {rounded} (a multiple of {m})")
            value = rounded
        return value
    if not isinstance(value, str):
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return str(value)
        raise ComposeError(f"{name}: expected text")
    if len(value) > MAX_TEXT:
        raise ComposeError(f"{name}: at most {MAX_TEXT} characters")
    return value


def compose(card: dict, wf: dict, inputs: dict, media_sizes: dict | None = None, loras: list | None = None, job: str = "") -> Composed:
    """Check the inputs against the card and write them into a copy of the graph."""
    if card.get("status") != "ready":
        why = {
            "needs-glue": "Fuobe rewrites this graph in code before it runs, and the harness doesn't do that yet",
            "untested": "it didn't pass the GPU test",
        }.get(card.get("status"), "it isn't marked ready")
        raise ComposeError(f"{card['id']} can't run from the harness: {why}. Use find to pick a ready recipe.")
    spec = card["inputs"]
    bind = card["bind"]
    inputs = {k: v for k, v in (inputs or {}).items() if v is not None}
    unknown = sorted(set(inputs) - set(spec))
    if unknown:
        raise ComposeError(f"Unknown inputs {', '.join(unknown)}. This recipe takes: {', '.join(sorted(spec))}")
    missing = [n for n in card.get("required", []) if n not in inputs and spec[n].get("default") in (None, "") and n != "prompt"]
    if "prompt" in card.get("required", []) and not str(inputs.get("prompt", "")).strip():
        missing.insert(0, "prompt")
    if missing:
        raise ComposeError(f"Missing inputs: {', '.join(missing)}")

    notes: list[str] = []
    checked = {name: _check_value(name, spec[name], v, notes) for name, v in inputs.items()}

    # Start from the tested defaults, then the agent's values.
    values = {k: v for k, v in (card.get("defaults") or {}).items() if k in bind}
    values.update({k: v for k, v in checked.items() if k in bind})

    crop = None
    if "width" in bind and "height" in bind and ("aspect_ratio" in checked or "resolution" in checked):
        if "width" in checked or "height" in checked:
            raise ComposeError("Give either width and height, or aspect_ratio and resolution, not both")
        shape = checked.get("aspect_ratio")
        if shape == "auto":
            src = next((media_sizes[n] for n in ("image", "video") if media_sizes and n in media_sizes), None)
            shape = f"{src[0]}:{src[1]}" if src else None
            if not src:
                notes.append('aspect_ratio "auto": the input\'s size was unknown, so the tested shape was kept')
        elif shape is not None and parse_ratio(shape) is None:
            raise ComposeError(f'aspect_ratio: give it as "16:9" or "auto", not {shape!r}')
        res = checked.get("resolution")
        if res is not None and res not in RES_SHORT_SIDE and res not in RES_AREA:
            raise ComposeError(f"resolution: one of {', '.join([*RES_SHORT_SIDE, *RES_AREA])}")
        canvas = workflow_canvas(card, shape, res)
        values["width"], values["height"] = canvas["width"], canvas["height"]
        crop = canvas.get("crop")
        if crop:
            notes.append(f"The model renders {canvas['width']}x{canvas['height']}; crop to {crop['width']}x{crop['height']} for the exact shape asked")

    if "frames" in bind and "duration" in checked and "frames" not in checked:
        d = card.get("defaults") or {}
        fps = float(values.get("fps") or d.get("fps") or 16)
        step = int(d.get("frameStep") or 4)
        values["frames"] = compute_frames(float(checked["duration"]), fps, step, (card.get("limits") or {}).get("maxFrames"))
    if "duration" in values and "duration" not in bind:
        values.pop("duration")

    for name in ("seed",):
        if name in bind and name not in checked:
            values[name] = random_seed()
    for name in ("filenamePrefix",):
        if name in bind:
            values[name] = f"harness/{card['id']}/{job or 'run'}"

    graph, missing_nodes = apply_bindings(wf, bind, values)
    if missing_nodes:
        raise ComposeError(f"The recipe's graph is missing nodes for: {', '.join(missing_nodes)}")
    if loras:
        clean = []
        for l in loras:
            f = l.get("file") if isinstance(l, dict) else None
            if not isinstance(f, str) or not MEDIA_NAME.match(f) or not f.endswith((".safetensors", ".ckpt", ".pt", ".gguf")):
                raise ComposeError("loras: each needs a file name in ComfyUI/models/loras, like {'file': 'x.safetensors', 'strength': 0.8}")
            clean.append({"file": f, "strength": float(l.get("strength", 1)), "target": l.get("target", "both")})
        graph = inject_loras(graph, clean)
    shown = {k: v for k, v in values.items() if k != "filenamePrefix"}
    return Composed(workflow=graph, values=shown, notes=notes, crop=crop)


def fill_template(template: str | None, prompt: str | None) -> str | None:
    """A preset's prompt with the agent's words put in ("{prompt}. The camera dollies in..."); no words drops the slot."""
    if not template:
        return prompt
    if prompt and prompt.strip():
        return template.replace("{prompt}", prompt.strip()) if "{prompt}" in template else f"{prompt.strip()}. {template}"
    return re.sub(r"^\s*[.,;:]\s*", "", template.replace("{prompt}", "")).strip()
