"""The six harness tools. Transport-free: mcp.py serves them over JSON-RPC, inside ComfyUI or over stdio."""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import re
import struct
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import recipes
from .comfy import ComfyClient, ComfyError
from .compose import ComposeError, compose, fill_template

MAX_UPLOAD = 512 * 2**20
MAX_WAIT = 600
TEXT_CAP = 8000

TOOLS = [
    {
        "name": "find",
        "title": "Find recipes",
        "description": (
            "Search the GPU-tested ComfyUI recipes by what you want to make. Returns ids, what each does, VRAM and download "
            "size. Start here, then describe the one you pick. 'does' filters by job: t2i, edit, t2v, i2v, flf2v, v2v, "
            "upscale-image, upscale-video, music, tts, sfx, image-to-3d, lipsync and more."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What to make, in a few words: 'image to video', 'remove background', 'song'."},
                "does": {"type": "string", "description": "Exact job filter, like 'i2v' or 't2i'."},
                "max_vram_gb": {"type": "number", "description": "Only recipes that fit this much GPU memory."},
                "include_unready": {"type": "boolean", "description": "Also list recipes the harness can't run yet."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 12},
            },
        },
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "describe",
        "title": "Describe a recipe",
        "description": (
            "One recipe's card: its inputs as JSON Schema, which are required, its outputs, models, node packs, VRAM, licence "
            "and test status, plus whether this ComfyUI has everything it needs."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "recipe": {"type": "string", "description": "Recipe id from find."},
                "check_setup": {"type": "boolean", "default": True, "description": "Check this ComfyUI for the models and nodes."},
            },
            "required": ["recipe"],
        },
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "prepare",
        "title": "Prepare a recipe",
        "description": (
            "What this ComfyUI is missing for a recipe, with download links and install commands. With download: true "
            "(only when the harness runs inside ComfyUI) it fetches the missing model files from the card's own links into "
            "ComfyUI's model folders; call prepare again to see progress. Ask the user before downloading: files can be tens of GB."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "recipe": {"type": "string"},
                "download": {"type": "boolean", "default": False},
            },
            "required": ["recipe"],
        },
    },
    {
        "name": "run",
        "title": "Run a recipe",
        "description": (
            "Queue a recipe (or a preset) on ComfyUI with your inputs. Media inputs take a data: URL, a file name already in "
            "ComfyUI's input folder, or (stdio server only) a local file path. aspect_ratio + resolution set the size and "
            "duration sets frames. Returns a job id at once; pass wait (seconds) to block until done, or call check."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "recipe": {"type": "string", "description": "Recipe id. Give this or preset."},
                "preset": {"type": "string", "description": "Preset id from presets: fills the recipe, prompt and settings."},
                "inputs": {"type": "object", "description": "Values for the recipe's inputs (see describe).", "additionalProperties": True},
                "loras": {
                    "type": "array",
                    "description": "Extra LoRAs from ComfyUI/models/loras, attached after the model loaders.",
                    "items": {
                        "type": "object",
                        "properties": {
                            "file": {"type": "string"},
                            "strength": {"type": "number", "default": 1},
                            "target": {"type": "string", "enum": ["both", "high", "low"], "description": "Wan 2.2: which noise expert."},
                        },
                        "required": ["file"],
                    },
                },
                "wait": {"type": "number", "minimum": 0, "maximum": MAX_WAIT, "default": 0, "description": "Seconds to wait for the result."},
                "save_to": {"type": "string", "description": "stdio server only: a folder to save the outputs in."},
            },
        },
    },
    {
        "name": "check",
        "title": "Check a job",
        "description": "Where a job is: queued (and its place), running, done with its outputs (view URLs, text), or failed with the reason and a fix.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "job": {"type": "string", "description": "Job id from run."},
                "wait": {"type": "number", "minimum": 0, "maximum": MAX_WAIT, "default": 0},
                "save_to": {"type": "string", "description": "stdio server only: a folder to save the outputs in."},
                "cancel": {"type": "boolean", "description": "Stop the job (removes it from the queue, or interrupts it if running)."},
            },
            "required": ["job"],
        },
    },
    {
        "name": "presets",
        "title": "Browse presets",
        "description": (
            "Ready-made directions: 108 camera motions, 255 effects and 134 apps, each tied to a recipe with a tuned prompt. "
            "Search them, then run with preset: <id>."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "kind": {"type": "string", "enum": ["motions", "effects", "apps"]},
                "query": {"type": "string"},
                "id": {"type": "string", "description": "Get one preset in full."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 20},
            },
        },
        "annotations": {"readOnlyHint": True},
    },
]


class ToolError(Exception):
    """A problem the agent can fix: returned as a tool error, not a protocol error."""


@dataclass
class Job:
    id: str
    recipe: str
    created: float
    values: dict
    crop: dict | None = None


@dataclass
class Download:
    url: str
    dest: Path
    total: int | None = None
    done: int = 0
    error: str | None = None
    finished: bool = False


@dataclass
class Harness:
    client: ComfyClient
    # "inside": served by ComfyUI itself; "stdio": a local process an agent started.
    mode: str = "stdio"
    # Inside ComfyUI: folder_paths, to read input sizes and download models.
    folder_paths: object | None = None
    jobs: dict = field(default_factory=dict)
    downloads: dict = field(default_factory=dict)
    _object_info: tuple = (0.0, None)

    # -- helpers -------------------------------------------------------------------------------------------------------

    async def classes(self) -> set:
        at, info = self._object_info
        if info is None or time.time() - at > 60:
            info = await self.client.object_info()
            self._object_info = (time.time(), info)
        return set(info)

    async def setup_report(self, card: dict) -> dict:
        wf = recipes.workflow(card["id"])
        report: dict = {"missing_models": [], "missing_nodes": [], "ready_to_run": False}
        try:
            have = await self.classes()
        except ComfyError as e:
            return {"error": str(e)}
        report["missing_nodes"] = sorted({n["class_type"] for n in wf.values()} - have)
        folders: dict = {}
        for m in card["needs"]["models"]:
            if m.get("optional"):
                continue
            if m["folder"] not in folders:
                folders[m["folder"]] = set(await self.client.models(m["folder"]))
            names = folders[m["folder"]]
            if m["file"] not in names and m["file"].replace("/", os.sep) not in names:
                report["missing_models"].append(m)
        report["ready_to_run"] = not report["missing_models"] and not report["missing_nodes"]
        if report["missing_nodes"]:
            report["node_packs"] = card["needs"]["nodePacks"]
        return report

    # -- tools ---------------------------------------------------------------------------------------------------------

    async def find(self, query=None, does=None, max_vram_gb=None, include_unready=False, limit=12):
        found = recipes.search(query, does, max_vram_gb, ready_only=not include_unready, limit=limit)
        out = {"recipes": [{k: r[k] for k in ("id", "title", "does", "status", "vramGb", "diskGb", "licence")} for r in found]}
        if not found:
            out["hint"] = "Nothing matched. Try fewer words, a 'does' value like t2i or i2v, or include_unready."
        try:
            stats = await self.client.system_stats()
            dev = (stats.get("devices") or [{}])[0]
            out["gpu"] = {"name": dev.get("name"), "vramGb": round((dev.get("vram_total") or 0) / 2**30, 1)}
        except ComfyError:
            out["gpu"] = None
        return out

    async def describe(self, recipe, check_setup=True):
        card = self._card(recipe)
        out = recipes.public_card(card)
        if check_setup:
            out["setup"] = await self.setup_report(card)
        return out

    async def prepare(self, recipe, download=False):
        card = self._card(recipe)
        report = await self.setup_report(card)
        if "error" in report:
            raise ToolError(report["error"])
        steps = []
        for m in report["missing_models"]:
            rel = f"models/{m['folder']}/{m['file']}"
            steps.append(
                {
                    "model": m["file"],
                    "folder": m["folder"],
                    "sizeGb": m.get("sizeGb"),
                    "url": m.get("url"),
                    "command": f'curl -L --create-dirs -o "ComfyUI/{rel}" "{m["url"]}"' if m.get("url") else None,
                }
            )
        for pack in card["needs"]["nodePacks"] if report["missing_nodes"] else []:
            steps.append({"nodePack": pack.get("name"), "repo": pack.get("repo"), "command": f"comfy node install {pack.get('name')}"})
        out = {"recipe": card["id"], "ready_to_run": report["ready_to_run"], "missing_nodes": report["missing_nodes"], "steps": steps}
        if card["needs"].get("autoDownloads"):
            out["note"] = "Some node packs download more files on the first run: " + ", ".join(card["needs"]["autoDownloads"])
        if download:
            out["downloads"] = self._start_downloads(card, report["missing_models"])
        elif self.downloads:
            out["downloads"] = self._download_status(card)
        return out

    async def run(self, recipe=None, preset=None, inputs=None, loras=None, wait=0, save_to=None):
        inputs = dict(inputs or {})
        if preset:
            p = recipes.preset(preset)
            if recipe and recipe != p["recipe"]:
                raise ToolError(f"Preset {preset} runs on {p['recipe']}, not {recipe}")
            recipe = p["recipe"]
            card = self._card(recipe)
            for k, v in (p.get("settings") or {}).items():
                if k in card["inputs"] and k not in inputs:
                    inputs[k] = v
            if p.get("prompt"):
                words = None if p.get("userPrompt") == "none" else inputs.get("prompt")
                inputs["prompt"] = fill_template(p["prompt"], words)
        if not recipe:
            raise ToolError("Give a recipe (from find) or a preset (from presets)")
        card = self._card(recipe)
        job_hint = hashlib.sha1(f"{time.time()}{recipe}".encode()).hexdigest()[:10]

        sizes: dict = {}
        for name, spec in card["inputs"].items():
            if spec.get("media") and name in inputs:
                inputs[name], size = await self._media(name, inputs[name])
                if size:
                    sizes[name] = size
        try:
            composed = compose(card, recipes.workflow(recipe), inputs, media_sizes=sizes, loras=loras, job=job_hint)
        except ComposeError as e:
            raise ToolError(str(e)) from None
        try:
            res = await self.client.queue_prompt(composed.workflow)
        except ComfyError as e:
            if e.status == 400 and isinstance(e.body, dict):
                raise ToolError(explain_comfy_error(e.body, card)) from None
            raise ToolError(str(e)) from None
        job = res["prompt_id"]
        self.jobs[job] = Job(job, recipe, time.time(), composed.values, composed.crop)
        out = {"job": job, "recipe": recipe, "values": composed.values}
        if composed.notes:
            out["notes"] = composed.notes
        if wait:
            out.update(await self.check(job, wait=wait, save_to=save_to))
        else:
            out["status"] = "queued"
            out["next"] = "Call check with this job id (wait up to 600 s per call)."
        return out

    async def check(self, job, wait=0, save_to=None, cancel=False):
        if not isinstance(job, str) or not re.match(r"^[A-Za-z0-9-]{1,64}$", job):
            raise ToolError("job: the id run returned")
        if cancel:
            return await self._cancel(job)
        deadline = time.time() + min(float(wait or 0), MAX_WAIT)
        delay = 0.5
        while True:
            state = await self._state(job)
            if state["status"] in ("done", "failed") or time.time() >= deadline:
                break
            await asyncio.sleep(delay)
            delay = min(delay * 1.5, 3)
        if state["status"] == "done" and save_to:
            await self._save(state, save_to)
        return state

    async def presets(self, kind=None, query=None, id=None, limit=20):
        try:
            if id:
                return recipes.preset(id)
            items = recipes.find_presets(kind, query, limit)
        except recipes.RecipeError as e:
            raise ToolError(str(e)) from None
        return {
            "presets": [
                {k: p.get(k) for k in ("id", "kind", "name", "category", "description", "recipe", "ready")} for p in items
            ],
            "next": "run with preset: <id> and the inputs it lists (presets with id: <id> shows them).",
        }

    # -- internals -----------------------------------------------------------------------------------------------------

    def _card(self, recipe_id) -> dict:
        try:
            return recipes.card(recipe_id)
        except recipes.RecipeError as e:
            raise ToolError(str(e)) from None

    async def _media(self, name: str, value) -> tuple[str, tuple | None]:
        """Upload a media input and return the name ComfyUI knows it by (and its size, when it's a picture)."""
        if not isinstance(value, str) or not value:
            raise ToolError(f"{name}: give a data: URL, a file in ComfyUI's input folder, or a local path")
        data = None
        ext = None
        if value.startswith("data:"):
            m = re.match(r"^data:([\w.+-]+/[\w.+-]+)?(;[^,]*)?,(.*)$", value, re.S)
            if not m or "base64" not in (m.group(2) or ""):
                raise ToolError(f"{name}: data URLs must be base64")
            try:
                data = base64.b64decode(m.group(3), validate=False)
            except ValueError:
                raise ToolError(f"{name}: the base64 data doesn't decode") from None
            ext = _ext_for((m.group(1) or "").lower())
        elif re.match(r"^https?://", value):
            raise ToolError(f"{name}: download the file first and pass it as a path or data: URL")
        elif self.mode == "stdio" and (os.sep in value or "/" in value or value.startswith("~")):
            path = Path(value).expanduser()
            if not path.is_file():
                raise ToolError(f"{name}: no file at {value}")
            if path.stat().st_size > MAX_UPLOAD:
                raise ToolError(f"{name}: files over 512 MB aren't uploaded")
            data = path.read_bytes()
            ext = path.suffix.lstrip(".").lower() or None
        else:
            # A file already in ComfyUI's input folder.
            if "/" in value or "\\" in value or ".." in value:
                raise ToolError(f"{name}: the HTTP server can't read paths; send the file as a data: URL, or use the stdio server")
            return value, self._input_size(value)
        if data is None or not data:
            raise ToolError(f"{name}: the file is empty")
        if len(data) > MAX_UPLOAD:
            raise ToolError(f"{name}: files over 512 MB aren't uploaded")
        ext = ext or _sniff_ext(data) or "bin"
        upload_name = f"harness_{hashlib.sha1(data).hexdigest()[:16]}.{ext}"
        try:
            stored = await self.client.upload(upload_name, data)
        except ComfyError as e:
            raise ToolError(f"{name}: upload failed: {e}") from None
        return stored, image_size(data)

    def _input_size(self, filename: str):
        if not self.folder_paths:
            return None
        try:
            path = Path(self.folder_paths.get_input_directory()) / filename
            with open(path, "rb") as f:
                return image_size(f.read(256 * 1024))
        except OSError:
            return None

    async def _state(self, job: str) -> dict:
        hist = await self.client.history(job)
        entry = hist.get(job)
        known = self.jobs.get(job)
        base = {"job": job, **({"recipe": known.recipe} if known else {})}
        if entry:
            status = entry.get("status") or {}
            if status.get("status_str") == "error":
                return {**base, "status": "failed", "error": _execution_error(status)}
            card = recipes.card(known.recipe) if known else None
            out = {**base, "status": "done", "outputs": self._outputs(entry, card)}
            if known and known.crop:
                out["crop"] = known.crop
            return out
        q = await self.client.queue()
        running = [i for i in q.get("queue_running") or [] if len(i) > 1 and i[1] == job]
        if running:
            return {**base, "status": "running"}
        pending = sorted(q.get("queue_pending") or [], key=lambda i: i[0])
        for pos, item in enumerate(pending):
            if len(item) > 1 and item[1] == job:
                return {**base, "status": "queued", "ahead": pos + len(q.get("queue_running") or [])}
        if known:
            # Between the queue and the history: finishing.
            return {**base, "status": "running"}
        raise ToolError(f"No job {job} on this ComfyUI (jobs are forgotten when ComfyUI restarts)")

    def _outputs(self, entry: dict, card: dict | None) -> list:
        outputs = entry.get("outputs") or {}
        declared = {o["node"]: o for o in (card or {}).get("outputs", [])}
        order = [n for n in declared if n in outputs] + [n for n in outputs if n not in declared]
        files = []
        for nid in order:
            ui = outputs[nid] or {}
            spec = declared.get(nid, {})
            texts = [t for t in ui.get("text") or [] if isinstance(t, str)]
            found = False
            for key, val in ui.items():
                if not isinstance(val, list):
                    continue
                for f in val:
                    if isinstance(f, dict) and f.get("filename") and f.get("type") == "output":
                        found = True
                        files.append(
                            {
                                "node": nid,
                                "kind": spec.get("kind") or _kind_for(f["filename"], key),
                                "filename": f["filename"],
                                "subfolder": f.get("subfolder", ""),
                                "url": self.client.view_url(f["filename"], f.get("subfolder", ""), "output"),
                            }
                        )
            if not found and texts and (spec.get("kind") == "text" or not declared):
                joined = "\n".join(texts)
                files.append({"node": nid, "kind": "text", "text": joined[:TEXT_CAP], **({"truncated": True} if len(joined) > TEXT_CAP else {})})
        return files

    async def _save(self, state: dict, folder: str) -> None:
        if self.mode != "stdio":
            state["save_to"] = "Ignored: only the stdio server saves files. Fetch the view URLs instead."
            return
        dest = Path(folder).expanduser()
        dest.mkdir(parents=True, exist_ok=True)
        for o in state.get("outputs", []):
            if "filename" not in o:
                continue
            data = await self.client.view(o["filename"], o["subfolder"], "output")
            path = dest / Path(o["filename"]).name
            path.write_bytes(data)
            o["saved"] = str(path)

    async def _cancel(self, job: str) -> dict:
        q = await self.client.queue()
        if any(len(i) > 1 and i[1] == job for i in q.get("queue_running") or []):
            await self.client.interrupt()
            return {"job": job, "status": "cancelled", "how": "interrupted the running job"}
        if any(len(i) > 1 and i[1] == job for i in q.get("queue_pending") or []):
            await self.client.delete_from_queue(job)
            return {"job": job, "status": "cancelled", "how": "removed from the queue"}
        return await self._state(job)

    # -- downloads (inside ComfyUI only) -------------------------------------------------------------------------------

    def _start_downloads(self, card: dict, missing: list) -> list:
        if self.mode != "inside" or not self.folder_paths:
            raise ToolError("Downloads run only when the harness is served by ComfyUI. Run the steps' commands instead.")
        started = []
        for m in missing:
            url = m.get("url") or ""
            if not url.startswith("https://"):
                started.append({"model": m["file"], "error": "no https link on the card"})
                continue
            try:
                base = self.folder_paths.get_folder_paths(m["folder"])[0]
            except (KeyError, IndexError, AttributeError):
                base = os.path.join(self.folder_paths.models_dir, m["folder"])
            dest = Path(base) / m["file"]
            if not dest.resolve().is_relative_to(Path(base).resolve()):
                started.append({"model": m["file"], "error": "bad file name"})
                continue
            key = str(dest)
            if key not in self.downloads or self.downloads[key].error:
                dl = Download(url, dest)
                self.downloads[key] = dl
                asyncio.get_running_loop().run_in_executor(None, _download, dl)
            started.append({"model": m["file"], "to": str(dest)})
        return started

    def _download_status(self, card: dict) -> list:
        out = []
        for dl in self.downloads.values():
            if not any(m["file"] in str(dl.dest) for m in card["needs"]["models"]):
                continue
            out.append(
                {
                    "file": dl.dest.name,
                    "doneGb": round(dl.done / 2**30, 2),
                    "totalGb": round(dl.total / 2**30, 2) if dl.total else None,
                    "finished": dl.finished,
                    **({"error": dl.error} if dl.error else {}),
                }
            )
        return out

    # -- dispatch ------------------------------------------------------------------------------------------------------

    async def call(self, name: str, args: dict):
        fn = {t["name"]: getattr(self, t["name"]) for t in TOOLS}.get(name)
        if not fn:
            raise ToolError(f"No tool {name}")
        props = next(t for t in TOOLS if t["name"] == name)["inputSchema"].get("properties", {})
        unknown = set(args or {}) - set(props)
        if unknown:
            raise ToolError(f"{name} doesn't take {', '.join(sorted(unknown))}")
        try:
            return await fn(**(args or {}))
        except recipes.RecipeError as e:
            raise ToolError(str(e)) from None
        except ComfyError as e:
            raise ToolError(str(e)) from None


def _download(dl: Download) -> None:
    import urllib.request

    part = dl.dest.with_name(dl.dest.name + ".part")
    try:
        dl.dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(dl.url, headers={"User-Agent": "comfyui-harness"})
        token = os.environ.get("HF_TOKEN")
        if token and "huggingface.co" in dl.url:
            req.add_header("Authorization", f"Bearer {token}")
        with urllib.request.urlopen(req, timeout=60) as res, open(part, "wb") as f:
            dl.total = int(res.headers.get("Content-Length") or 0) or None
            while chunk := res.read(8 * 2**20):
                f.write(chunk)
                dl.done += len(chunk)
        part.replace(dl.dest)
        dl.finished = True
    except Exception as e:  # noqa: BLE001 - reported to the agent
        dl.error = str(e)[:300]


# ---------------------------------------------------------------------------------------------------------------------
# Errors, kinds and picture sizes


def explain_comfy_error(body: dict, card: dict | None = None) -> str:
    """ComfyUI's validation answer as sentences with a fix (ported from Fuobe's explainComfyError)."""
    parts = []
    err = body.get("error") or {}
    for node_id, ne in list((body.get("node_errors") or {}).items())[:24]:
        cls = str((ne or {}).get("class_type") or f"node {node_id}")[:128]
        for e in ((ne or {}).get("errors") or [])[:6]:
            message = str(e.get("message") or "")[:300]
            extra = e.get("extra_info") or {}
            received = extra.get("received_value")
            if "not in list" in message and received is not None:
                m = next((m for m in (card or {}).get("needs", {}).get("models", []) if m["file"] == received), None)
                if m:
                    parts.append(f'Missing model "{received}": put it in ComfyUI/models/{m["folder"]}' + (f" (download: {m['url']})" if m.get("url") else "") + ". prepare lists every missing file.")
                else:
                    parts.append(f'ComfyUI can\'t find "{str(received)[:200]}" ({cls}.{extra.get("input_name", "input")})')
            else:
                details = str(e.get("details") or "")[:300]
                parts.append(f"{cls}: {message or 'error'}" + (f" ({details})" if details else ""))
    if not parts and err:
        msg = str(err.get("message") or "")
        if "node" in msg.lower() and "not found" in msg.lower() or err.get("type") == "missing_node_type":
            parts.append(f"{msg} {err.get('details') or ''}".strip() + ". Install the recipe's node packs: prepare lists them.")
        else:
            parts.append(f"{msg} {err.get('details') or ''}".strip())
    seen = []
    for p in parts:
        if p not in seen:
            seen.append(p)
    return "\n".join(seen[:20]) or "ComfyUI refused the graph. Check the setup with describe, then retry."


def _execution_error(status: dict) -> str:
    for kind, data in status.get("messages") or []:
        if kind == "execution_error":
            msg = f"{data.get('node_type', 'A node')} failed: {str(data.get('exception_message', '')).strip()[:600]}"
            if "out of memory" in msg.lower() or "OutOfMemory" in str(data.get("exception_type", "")):
                msg += " Try a smaller resolution or duration, or a recipe with less VRAM."
            return msg
        if kind == "execution_interrupted":
            return "The job was interrupted."
    return "The job failed in ComfyUI. Its console has the details."


_KIND_EXT = {
    "image": {"png", "jpg", "jpeg", "webp", "gif", "bmp", "tif", "tiff", "exr"},
    "video": {"mp4", "webm", "mov", "mkv", "avi"},
    "audio": {"wav", "mp3", "flac", "ogg", "m4a", "opus"},
    "model3d": {"glb", "gltf", "obj", "ply", "spz", "splat", "fbx", "usdz"},
    "text": {"txt", "json", "srt", "vtt", "md"},
}


def _kind_for(filename: str, key: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower()
    for kind, exts in _KIND_EXT.items():
        if ext in exts:
            return kind
    return {"gifs": "video", "videos": "video", "audio": "audio", "3d": "model3d"}.get(key, "file")


def _ext_for(mime: str) -> str | None:
    return {
        "image/png": "png",
        "image/jpeg": "jpg",
        "image/webp": "webp",
        "image/gif": "gif",
        "video/mp4": "mp4",
        "video/webm": "webm",
        "video/quicktime": "mov",
        "audio/wav": "wav",
        "audio/x-wav": "wav",
        "audio/mpeg": "mp3",
        "audio/flac": "flac",
        "audio/ogg": "ogg",
        "model/gltf-binary": "glb",
    }.get(mime)


def _sniff_ext(data: bytes) -> str | None:
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return "wav"
    if data[4:8] == b"ftyp":
        return "mp4"
    if data[:4] == b"\x1aE\xdf\xa3":
        return "webm"
    if data[:3] == b"ID3" or data[:2] == b"\xff\xfb":
        return "mp3"
    if data[:4] == b"fLaC":
        return "flac"
    if data[:4] == b"glTF":
        return "glb"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    return None


def image_size(data: bytes) -> tuple[int, int] | None:
    """Width and height of a PNG, JPEG, WebP or GIF from its first bytes; None for anything else."""
    try:
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", data[16:24])
        if data[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", data[6:10])
        if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            chunk = data[12:16]
            if chunk == b"VP8X":
                w = int.from_bytes(data[24:27], "little") + 1
                h = int.from_bytes(data[27:30], "little") + 1
                return w, h
            if chunk == b"VP8 ":
                w, h = struct.unpack("<HH", data[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if chunk == b"VP8L":
                b = data[21:25]
                w = 1 + (((b[1] & 0x3F) << 8) | b[0])
                h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
                return w, h
        if data[:3] == b"\xff\xd8\xff":
            i = 2
            while i < len(data) - 9:
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                    return w, h
                if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
                    i += 2
                    continue
                i += 2 + struct.unpack(">H", data[i + 2 : i + 4])[0]
    except (struct.error, IndexError):
        return None
    return None


def as_text(result) -> str:
    return json.dumps(result, indent=1, ensure_ascii=False)
