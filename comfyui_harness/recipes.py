"""Recipe cards: load, search and describe them."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

_HERE = Path(__file__).resolve().parent


def _data_dir(name: str) -> Path:
    # In a wheel the data sits inside the package; in a checkout (and a ComfyUI custom_nodes folder) beside it.
    inside = _HERE / name
    return inside if inside.is_dir() else _HERE.parent / name


RECIPES_DIR = _data_dir("recipes")
PRESETS_DIR = _data_dir("presets")

# Words an agent uses for a job, and the "does" values they mean.
DOES_ALIASES = {
    "image": ["t2i", "edit", "inpaint", "outpaint", "upscale-image", "style-reference"],
    "picture": ["t2i", "edit"],
    "photo": ["t2i", "edit"],
    "video": ["t2v", "i2v", "flf2v", "v2v"],
    "clip": ["t2v", "i2v", "v2v"],
    "animate": ["i2v", "flf2v", "motion-transfer", "still-motion"],
    "edit": ["edit", "inpaint", "remove-object"],
    "upscale": ["upscale-image", "upscale-video"],
    "music": ["music"],
    "song": ["music"],
    "voice": ["tts", "voice-design", "voice-change", "enhance-voice", "dialogue"],
    "speech": ["tts", "dialogue", "transcribe"],
    "sound": ["sfx", "v2a", "music"],
    "3d": ["image-to-3d", "splat", "scene-3d"],
    "background": ["bg-remove", "bg-remove-video"],
    "lipsync": ["lipsync"],
}


class RecipeError(ValueError):
    """A recipe that doesn't exist or can't be used as asked."""


@lru_cache(maxsize=1)
def index() -> list[dict]:
    return json.loads((RECIPES_DIR / "index.json").read_text())["recipes"]


@lru_cache(maxsize=1)
def comfy_pin() -> dict:
    return json.loads((RECIPES_DIR / "index.json").read_text())["comfyui"]


_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")


@lru_cache(maxsize=512)
def card(recipe_id: str) -> dict:
    if not isinstance(recipe_id, str) or not _ID.match(recipe_id):
        raise RecipeError(f"No recipe called {recipe_id!r}")
    path = RECIPES_DIR / recipe_id / "recipe.json"
    if not path.is_file():
        near = [r["id"] for r in search(recipe_id, limit=3, ready_only=False)]
        hint = f" Did you mean {', '.join(near)}?" if near else ""
        raise RecipeError(f"No recipe called {recipe_id!r}.{hint}")
    return json.loads(path.read_text())


def workflow(recipe_id: str) -> dict:
    card(recipe_id)  # validates the id
    return json.loads((RECIPES_DIR / recipe_id / "workflow.json").read_text())


def _words(text: str) -> list[str]:
    return [w for w in re.split(r"[^a-z0-9.]+", text.lower()) if w]


def search(
    query: str | None = None,
    does: str | None = None,
    max_vram_gb: float | None = None,
    ready_only: bool = True,
    limit: int = 20,
) -> list[dict]:
    """Rank cards by how well their id, title and job match the query words."""
    words = _words(query or "")
    wanted_does: set[str] = set()
    if does:
        wanted_does = {does}
    out = []
    for r in index():
        if ready_only and r["status"] != "ready":
            continue
        if wanted_does and r["does"] not in wanted_does:
            continue
        vram = r.get("vramGb")
        if max_vram_gb is not None and isinstance(vram, (int, float)) and vram > max_vram_gb:
            continue
        score = 0.0
        hay = " ".join([r["id"], r["title"], r["does"]]).lower()
        for w in words:
            if w == r["does"]:
                score += 4
            if w in DOES_ALIASES and r["does"] in DOES_ALIASES[w]:
                score += 3
            if w in _words(r["title"]):
                score += 2
            elif w in hay:
                score += 1
        if words and score == 0:
            continue
        # Smaller downloads first among equals: easier to try.
        out.append((score, -(r.get("diskGb") or 0), r))
    out.sort(key=lambda t: (t[0], t[1]), reverse=True)
    return [r for _, _, r in out[: max(1, min(int(limit), 100))]]


def public_card(c: dict) -> dict:
    """The card as an agent sees it: without the graph wiring."""
    return {k: v for k, v in c.items() if k not in {"bind", "defaults"}}


@lru_cache(maxsize=4)
def presets(kind: str) -> list[dict]:
    if kind not in {"motions", "effects", "apps"}:
        raise RecipeError('Preset kinds are "motions", "effects" and "apps"')
    path = PRESETS_DIR / f"{kind}.json"
    return json.loads(path.read_text()) if path.is_file() else []


def find_presets(kind: str | None = None, query: str | None = None, limit: int = 20) -> list[dict]:
    kinds = [kind] if kind else ["motions", "effects", "apps"]
    words = _words(query or "")
    out = []
    for k in kinds:
        for p in presets(k):
            hay = " ".join(filter(None, [p["id"], p["name"], p.get("category") or "", p.get("description") or ""])).lower()
            score = sum(2 if w in _words(p["name"]) else 1 for w in words if w in hay)
            if words and not score:
                continue
            out.append((score, {"kind": k, **p}))
    out.sort(key=lambda t: t[0], reverse=True)
    return [p for _, p in out[: max(1, min(int(limit), 100))]]


def preset(preset_id: str) -> dict:
    for k in ("motions", "effects", "apps"):
        for p in presets(k):
            if p["id"] == preset_id:
                return {"kind": k, **p}
    raise RecipeError(f"No preset called {preset_id!r}")
