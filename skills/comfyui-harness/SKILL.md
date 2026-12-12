---
name: comfyui-harness
description: Make images, video, sound and 3D on the user's own ComfyUI through the comfyui-harness MCP tools (find, describe, prepare, run, check, presets). Use whenever the user wants something generated or edited locally with open models, or mentions ComfyUI.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Drive the harness

The harness turns ComfyUI into six tools. Every recipe behind them is a ComfyUI graph that passed a GPU test, with
named inputs. You never build or edit graphs: you pick a recipe, fill its inputs and read the result.

## The loop

1. **find** what can do the job. Pass `does` when you know the job (`t2i`, `edit`, `i2v`, `t2v`, `flf2v`, `v2v`,
   `upscale-image`, `music`, `tts`, `image-to-3d` ...) or a few words in `query`. `find` also returns the GPU's VRAM:
   pass `max_vram_gb` with it so you only see recipes that fit.
2. **describe** the one you pick. Read `inputs` (JSON Schema), `required`, `needs` and `setup`.
   - `setup.ready_to_run: false` means models or node packs are missing.
3. **prepare** when setup is missing. It lists each file with its size and link.
   - Tell the user what it will download (total GB) and ask before calling `prepare` with `download: true`.
   - Missing node packs are installed by the user (ComfyUI Manager or `comfy node install <name>`), then ComfyUI restarts.
4. **run** with `inputs`. Return immediately with a job id, or pass `wait` (seconds, up to 600).
5. **check** the job until `done` or `failed`. A video takes minutes: wait in steps of 300 s, and tell the user
   it is still rendering between checks.

## Inputs that save work

- `aspect_ratio` (`"16:9"`, `"9:16"`, `"1:1"`, `"auto"`) and `resolution` (`"480p"`, `"720p"`, `"1080p"`, `"1K"`, `"2K"`)
  set width and height on the model's own grid and inside its limits. Prefer them to raw `width` and `height`.
  `"auto"` takes the input picture's shape.
- `duration` (seconds) sets `frames` on the model's frame grid (4n+1 for Wan, 8n+1 for LTX).
- `seed` is random when left out. Give one to reproduce a result, or to vary only the prompt.
- Media inputs (`image`, `video`, `audio`, `mask` ...) take a `data:` URL, a file name already in ComfyUI's input
  folder, or a local path (stdio server only). Web URLs are refused: download first.
- `loras`: extra LoRAs from `ComfyUI/models/loras`, attached after the model loaders. For Wan 2.2, `target: "high"`
  or `"low"` picks the noise expert.

## Presets

`presets` lists 108 camera motions, 255 effects and 134 apps. Each names its recipe and carries a tuned prompt.
`run` with `preset: <id>` fills the recipe, the prompt and its settings; your `prompt` goes in front of the
preset's direction ("A lighthouse at dusk. The camera performs a smooth, steady dolly in...").

## Prompts

- Images: subject, then setting, light, lens and style. One idea per picture.
- Video: one shot per clip. Subject and action first, then camera move, then light and mood. 3 to 5 s is the sweet
  spot for most open video models; longer clips drift.
- Image to video: describe the motion, not the picture: the picture is already there.
- Keep the recipe's tested `steps`, `cfg` and `shift` unless the user asks for a change.

## When it fails

- `failed` with out of memory: lower `resolution` or `duration`, or `find` a recipe with less VRAM.
- `Missing model`: call `prepare` and follow its steps.
- A refusal before the job starts names the input to fix. Fix it and run again; don't guess other inputs.
- A recipe with `status` other than `ready` can't run here yet. Pick another from `find`.

## Licences

Check the card's `licence` before work the user will sell. Some open models limit commercial use. MiniMax H3
recipes are not licensed in the US, EU, UK or South Korea.

## Results

`check` returns each output's `kind` and a `url` on the user's ComfyUI. With the stdio server, pass `save_to` (a
folder) to save the files and get their paths. Show the user the result, then offer the next step (another take with
a new seed, an upscale, a longer cut), not a list of everything possible.
