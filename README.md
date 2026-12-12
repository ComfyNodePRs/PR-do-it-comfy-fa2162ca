<p align="center"><img src="assets/banner.png" alt="Harness for ComfyUI: a matte black critter with half-lidded cream eyes on Sloosh yellow" width="100%"></p>

# Harness for ComfyUI

**ComfyUI, minus the UI.** Your agent picks a GPU-tested recipe, fills in its inputs and gets the files back. There's no
graph to wire and no new app to learn.

- **284 recipes**: ComfyUI graphs with named, typed inputs. 187 run straight from their inputs; the rest are listed with
  what they still need.
- **6 tools** over MCP: `find`, `describe`, `prepare`, `run`, `check`, `presets`.
- **497 presets**: 108 camera motions, 255 effects and 134 apps, each with a tuned prompt.
- **Skills**: creative playbooks (product shoots, UGC ads, thumbnails, short films and more) written for these tools.

It runs inside the ComfyUI you already have, as one node pack with no extra Python packages.

<p align="center"><img src="docs/diagrams/harness-flow.svg" alt="An AI agent calls the harness over MCP. The harness reads a recipe card and presets, then sends a filled graph to ComfyUI, which saves the outputs." width="100%"></p>

## Why

Agents are good at deciding what to make and bad at wiring nodes. Agents that build graphs node by node fail on the
details: frame counts off the model's grid, sizes the model wasn't trained on, a missing loader. The harness ships
graphs that already rendered on a GPU. The agent only fills in their inputs, and the harness keeps every value
inside what the model was tested with.

## Install

**1. Add the node pack to ComfyUI.** Restart ComfyUI after.

```bash
cd ComfyUI/custom_nodes
```

```bash
git clone https://github.com/saitec/comfyui-harness
```

The MCP server is now at `http://127.0.0.1:8188/harness/mcp`, and a **Harness** tab sits in the ComfyUI sidebar.
From that tab you can copy the address, browse recipes and open any recipe on the canvas.

**2. Connect your agent.** Pick one:

| Agent | How |
|---|---|
| Claude Code, with skills | `/plugin marketplace add saitec/comfyui-harness`, then `/plugin install comfyui-harness@comfyui-harness` |
| Claude Code, MCP only | `claude mcp add --transport http comfyui http://127.0.0.1:8188/harness/mcp` |
| Any MCP client (HTTP) | URL `http://127.0.0.1:8188/harness/mcp` |
| Any MCP client (stdio) | `uvx --from git+https://github.com/saitec/comfyui-harness comfyui-harness --comfy http://127.0.0.1:8188` |

The stdio server talks to any ComfyUI from outside, so it works without step 1. It can also read local files and save
results to disk. The Claude Code plugin uses it, so it needs [uv](https://docs.astral.sh/uv/); set `COMFYUI_URL` if
ComfyUI isn't on `127.0.0.1:8188`.

Codex (`~/.codex/config.toml`):

```toml
[mcp_servers.comfyui]
command = "uvx"
args = ["--from", "git+https://github.com/saitec/comfyui-harness", "comfyui-harness"]
```

## Use it

Ask for what you want: *"make a 5 second clip of this photo with a slow dolly in"*. The agent runs the loop:

```text
find(does: "i2v", max_vram_gb: 24)                 → wan22-i2v-14b, ...  (and your GPU: 24 GB)
describe(recipe: "wan22-i2v-14b")                   → inputs, models, licence; setup: ready_to_run
run(preset: "motion-dolly-in", inputs: {image: "./photo.jpg", duration: 5}) → job
check(job, wait: 300, save_to: "./out")             → done: ./out/..._00001_.mp4
```

The same tools work from a shell, which is handy for scripts and for checking a setup:

```bash
uvx --from git+https://github.com/saitec/comfyui-harness comfyui-harness find image to video --vram 16
```

```bash
uvx --from git+https://github.com/saitec/comfyui-harness comfyui-harness run flux1-schnell-t2i prompt="a red fox in fresh snow" aspect_ratio=16:9 --wait 300 --save ./out
```

### The tools

| Tool | What it does |
|---|---|
| `find` | Search recipes by job (`does`: `t2i`, `edit`, `i2v`, `t2v`, `upscale-video`, `music`, `tts`, `image-to-3d` ...) or words. Filters by VRAM and reports the GPU. |
| `describe` | One card: inputs as JSON Schema, required inputs, outputs, models, node packs, licence, test status, and whether this ComfyUI has everything. |
| `prepare` | What's missing, with download links and install commands. `download: true` fetches the models into ComfyUI's folders (node pack only; ask the user first). |
| `run` | Queue a recipe or a preset. Media inputs take a `data:` URL, a file in ComfyUI's input folder, or a local path (stdio). Returns a job id, or waits. |
| `check` | Queued (and the place in the queue), running, done with outputs, or failed with the reason and a fix. Can save files and cancel jobs. |
| `presets` | Browse motions, effects and apps; run one with `preset: <id>`. |

Inputs that save the agent work:

- `aspect_ratio` (`"16:9"`, `"auto"`) and `resolution` (`"480p"` ... `"1080p"`, `"1K"`, `"2K"`) set width and height on
  the model's trained sizes and grid, within its limits. `"auto"` takes the input picture's shape.
- `duration` in seconds sets `frames` on the model's frame grid (4n+1 for Wan, 8n+1 for LTX).
- `seed` is random unless given. `loras` attaches extra LoRAs after the model loaders.

## Recipe cards

Each recipe is a folder: `recipes/<id>/workflow.json` (the ComfyUI API graph) and `recipes/<id>/recipe.json` (the card).

```json
{
  "id": "flux1-schnell-t2i",
  "title": "FLUX.1 [schnell] Text to Image",
  "does": "t2i",
  "status": "ready",
  "inputs": {
    "prompt": { "type": "string", "description": "What to make, in words. ..." },
    "width": { "type": "integer", "default": 1024, "maximum": 2048, "multipleOf": 16 },
    "aspect_ratio": { "type": "string", "description": "Shape of the result, like \"16:9\" ..." }
  },
  "required": ["prompt"],
  "outputs": [{ "node": "9", "kind": "image" }],
  "needs": { "vramGb": 24, "diskGb": 34.2, "models": [{ "file": "...", "folder": "diffusion_models", "url": "https://...", "sizeGb": 23.8 }], "nodePacks": [] },
  "licence": "Apache-2.0 (commercial use OK)",
  "tested": { "comfyui": "0.42.0", "passed": true }
}
```

`status` is one of:

- `ready`: passed the GPU test and runs from its inputs alone (187).
- `needs-glue`: Fuobe rewrites the graph in code before it runs, for example by expanding captions or using MiniMax
  H3's canvas rules (76). The harness lists these but refuses to run them.
- `untested`: didn't pass the GPU test (21).

Browse them all on the [docs site](https://saitec.github.io/comfyui-harness/#recipes) or in `recipes/index.json`.

## Security

- The MCP route refuses browser requests from other sites (it checks `Origin`), so a web page can't drive your GPU.
- Set `HARNESS_TOKEN` in ComfyUI's environment to require `Authorization: Bearer <token>` on `/harness/mcp`. Do this
  whenever ComfyUI listens beyond localhost.
- Over HTTP, media inputs are data URLs or names of files already in ComfyUI's input folder. Paths and web URLs are
  refused. Only the stdio server, which runs as you on your machine, reads local paths.
- Agents only set values a card declares. They can't add nodes or edit the graph.
- `prepare` downloads only the links on the card, into ComfyUI's model folders.

## Licences

The code is MIT. Recipes, presets and the sizing rules come from [Fuobe](https://github.com/workingprototype/Fuobe)
(MIT): see [NOTICE.md](NOTICE.md). Every model has its own licence, shown on its card. Some limit commercial use, and
MiniMax H3's licence excludes the US, EU, UK and South Korea. This is an independent project, not made or endorsed
by Comfy Org.

## Develop

```bash
python -m unittest discover -s tests -t .
```

The tests run against a fake ComfyUI (`tests/fake_comfy.py`), with no GPU needed. `tests/fixtures/parity.json` holds
7,992 canvas sizes and 504 frame and size cases computed by Fuobe's TypeScript, and the Python port has to match
every one. To rebuild the cards from a Fuobe checkout:

```bash
python scripts/import_fuobe.py ../Fuobe --catalog build/catalog.json
```

`build/catalog.json` comes from `node scripts/dump_catalog.mjs ../Fuobe build/catalog.json` (needs `esbuild`).
