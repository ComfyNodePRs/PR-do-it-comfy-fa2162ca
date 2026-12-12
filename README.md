<p align="center"><img src="assets/banner.png" alt="Do It Comfy: Purl, the black clay cat with half-shut cream eyes, on Sloosh yellow" width="100%"></p>

<h1 align="center">Every interface is a harness now.</h1>

<p align="center"><b>Do It Comfy: your agent drives ComfyUI.</b> The terminal, the chat window, your editor, the canvas, a cloud agent on your phone:<br>
wherever your agent lives becomes a full creative studio. Nobody needs one more app. <code>( ◕‿◕ )</code></p>

<p align="center">
<a href="#install"><b>Install</b></a> ·
<a href="https://saitec.github.io/do-it-comfy/connect/"><b>Connect an agent</b></a> ·
<a href="#watch"><b>Watch it work</b></a> ·
<a href="GALLERY.md"><b>Gallery</b></a> ·
<a href="https://saitec.github.io/do-it-comfy/"><b>Docs site</b></a> ·
<a href="#the-tools"><b>Tools</b></a> ·
<a href="skills/"><b>Skills</b></a>
</p>

```text
   ( ◕‿◕ )  your agent                 the harness                    your GPU
  ┌──────────────────────┐   MCP   ┌──────────────────────┐  graph  ┌────────────┐
  │ Claude · Duet · Grok │ ──────▶ │ 284 recipes          │ ──────▶ │  ComfyUI   │ ──▶ ✧ files
  │ Muse · Cursor · CLI  │ ◀────── │ 497 presets · 6 tools│ ◀────── │            │
  └──────────────────────┘ results └──────────────────────┘ outputs └────────────┘
```

<table>
<tr><td width="50%"><img src="docs/gallery/showcase/motions.webp" alt="Twelve camera motions playing side by side" width="100%"></td><td width="50%"><img src="docs/gallery/showcase/effects.webp" alt="Twelve effects playing side by side" width="100%"></td></tr>
<tr><td width="50%"><img src="docs/gallery/showcase/apps.webp" alt="Twelve apps showing their results" width="100%"></td><td width="50%"><img src="docs/gallery/showcase/fx.webp" alt="Twelve FX tools: swaps, motion control, green screen, depth" width="100%"></td></tr>
</table>

Your agent picks a GPU-tested recipe, fills in its inputs and gets the files back. There's no graph to wire, no
node to find and no new app to learn.

<a id="whats-inside"></a>
## ʕ•ᴥ•ʔ What's inside

| | |
|---|---|
| **284 recipes** | ComfyUI graphs with named, typed inputs. 187 run straight from their inputs; the rest are listed with what they still need. |
| **497 presets** | 108 camera motions, 255 effects and 134 apps, each a tuned prompt on a tested recipe. |
| **6 tools** over MCP | `find`, `describe`, `prepare`, `run`, `check`, `presets`. |
| **23 skills** | Creative playbooks (product shoots, UGC ads, thumbnails, short films and more) written for these tools. |

It runs inside the ComfyUI you already have, as one node pack with no extra Python packages.

<a id="watch"></a>
## (ノ◕ヮ◕)ノ✧ Watch it work

<img align="right" src="assets/critters/bird-tilt.gif" width="112" alt="Sloo, the clay bird, tilting its head">

Fifteen short films, one beat each: setting the harness up in a cloud agent, then what it does once it's there.

<table>
<tr><td align="center" width="33%" valign="top"><img src="docs/stages/connect-every.gif" alt="One server, every agent: Claude, Grok Bot and Muse call the same <code>find</code>" width="100%"><br><b>One server, every agent</b><br><sub>Claude, Grok Bot and Muse call the same <code>find</code></sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/connect-serve.gif" alt="A safe public address: token · Caddy · tunnel: only <code>/harness/mcp</code> gets out" width="100%"><br><b>A safe public address</b><br><sub>token · Caddy · tunnel: only <code>/harness/mcp</code> gets out</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/connect-claude.gif" alt="Claude: a custom connector: URL, plus the token as a request header" width="100%"><br><b>Claude: a custom connector</b><br><sub>URL, plus the token as a request header</sub></td></tr>
<tr><td align="center" width="33%" valign="top"><img src="docs/stages/connect-grok.gif" alt="Grok Bot: ask, then approve: the approval card, then six tools" width="100%"><br><b>Grok Bot: ask, then approve</b><br><sub>the approval card, then six tools</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/connect-muse.gif" alt="Muse: Connectors: URL, then the key in Muse’s own prompt" width="100%"><br><b>Muse: Connectors</b><br><sub>URL, then the key in Muse’s own prompt</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/duet-first.gif" alt="Duet texts first: new photos in Drive, and an offer" width="100%"><br><b>Duet texts first</b><br><sub>new photos in Drive, and an offer</sub></td></tr>
<tr><td align="center" width="33%" valign="top"><img src="docs/stages/duet-find.gif" alt="It picks what fits: recipes checked against your GPU" width="100%"><br><b>It picks what fits</b><br><sub>recipes checked against your GPU</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/duet-prepare.gif" alt="It asks before downloads: 4 files, 35.6 GB, then fetched" width="100%"><br><b>It asks before downloads</b><br><sub>4 files, 35.6 GB, then fetched</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/duet-presets.gif" alt="Pick a shot by name: 497 presets, as pictures" width="100%"><br><b>Pick a shot by name</b><br><sub>497 presets, as pictures</sub></td></tr>
<tr><td align="center" width="33%" valign="top"><img src="docs/stages/duet-run.gif" alt="Render, and watch: queued → rendering → done" width="100%"><br><b>Render, and watch</b><br><sub>queued → rendering → done</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/grid-snap.gif" alt="On the model’s grid: 7.3 s → 117 frames · 21:9 → 1280×544" width="100%"><br><b>On the model’s grid</b><br><sub>7.3 s → 117 frames · 21:9 → 1280×544</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/recover.gif" alt="When a run fails: out of memory → a smaller run that works" width="100%"><br><b>When a run fails</b><br><sub>out of memory → a smaller run that works</sub></td></tr>
<tr><td align="center" width="33%" valign="top"><img src="docs/stages/duet-gallery.gif" alt="A whole launch: every tile is a preset" width="100%"><br><b>A whole launch</b><br><sub>every tile is a preset</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/duet-surfaces.gif" alt="Every surface: the same calls from a terminal" width="100%"><br><b>Every surface</b><br><sub>the same calls from a terminal</sub></td><td align="center" width="33%" valign="top"><img src="docs/stages/duet-brief.gif" alt="The morning brief: what your GPU made overnight" width="100%"><br><b>The morning brief</b><br><sub>what your GPU made overnight</sub></td></tr>
</table>

<sub>Made with the <a href="https://github.com/benjitaylor/skills">Stageshow</a> kit (MIT). The scenes' source is in <code>site/</code>. Grok Bot, Muse and Claude screens are drawn plainly from their public docs, without their logos.</sub>

<a id="connect"></a>
## ┌( ಠ‿ಠ)┘ Connect a cloud agent

<img align="right" src="assets/critters/dog-wag.gif" width="112" alt="Boof, the clay dog, wagging">

Claude (and Duet), Grok Bot and Muse run in the cloud, so they need a public HTTPS address for your ComfyUI. A tunnel
gives you one. But a tunnel publishes **all** of ComfyUI, its own `/prompt` API included, so put
[`deploy/Caddyfile`](deploy/Caddyfile) in front: only the harness gets through, and the harness checks your token.

```text
  Claude · Duet ──┐
  Grok Bot ───────┼──▶  https://you.trycloudflare.com  ──▶  Caddy :8190  ──▶  ComfyUI :8188
  Muse ───────────┘     (tunnel: HTTPS on 443)              │                  /harness/mcp
                                                             ├─ /harness/mcp ✓   checks HARNESS_TOKEN
                                                             ├─ /harness/status ✓
                                                             └─ everything else → 404   (ง •̀_•́)ง
```

From the ComfyUI folder:

```bash
export HARNESS_TOKEN=$(openssl rand -hex 24)
python main.py &
caddy run --config custom_nodes/do-it-comfy/deploy/Caddyfile &
cloudflared tunnel --url http://localhost:8190
```

Then add `https://<your-tunnel>/harness/mcp` to the agent:

| Agent | Where | Token |
|---|---|---|
| **Claude & Duet** | Customize › Connectors › Add custom connector | Advanced settings › No sign-in › request header `Authorization: Bearer <token>` |
| **Grok Bot** | Ask it in chat to add an MCP server, then check the approval card | header `X-API-Key: <token>`; if it takes only a URL, `…/harness/mcp?key=<token>` |
| **Muse** | Settings › Connectors › Add custom connector (or ask Muse) | its credential prompt: header `X-API-Key`, never in the chat |

The harness takes the token as `Authorization: Bearer`, `X-API-Key`, `X-Harness-Token` or, for URL-only clients,
`?key=`. **[The setup page](https://saitec.github.io/do-it-comfy/connect/)** writes every step for your address and
a fresh token, with copy buttons. A quick tunnel changes address each time; use a named tunnel to keep one. Menus
follow each product's public docs as of December 2026 and may change.

<a id="surfaces"></a>
## (•̀ᴗ•́)و Your agent is the interface

The harness speaks MCP, so any place an agent works is a front end for ComfyUI. Same tools, same recipes, same
files on your disk.

| Where you work | What you get | Ask it |
|---|---|---|
| **Claude Code** (terminal) | The plugin: MCP server plus 23 creative skills | *"shoot this bottle on marble, four angles"* |
| **Claude, Duet, Grok Bot, Muse** | A custom connector or MCP server, [set up as above](#connect) | *"make launch visuals from the new photos"* |
| **Claude Desktop and other MCP apps** | The stdio server in the app's MCP settings | *"make my logo a 5 s spinning 3D clip"* |
| **Cursor, VS Code, Zed** | Assets made next to the code that uses them | *"fill public/ with 6 hero shots for this page"* |
| **Codex and other agents** | The stdio server, talking to any ComfyUI on your network | `run(preset: "effect-sand-storm", …)` |
| **The ComfyUI canvas** | A sidebar tab: MCP address, every recipe, *Open on canvas* | click a card |
| **Scripts and CI** | The same tools as shell commands | `do-it-comfy run --preset motion-dolly-in image=shot.jpg` |

<p align="center"><img src="docs/diagrams/harness-flow.svg" alt="An AI agent calls the harness over MCP. The harness reads a recipe card and presets, then sends a filled graph to ComfyUI, which saves the outputs." width="100%"></p>

<a id="what-it-makes"></a>
## ✧ What it makes ✧

Every picture here was rendered on ComfyUI by the graphs this repo ships. Ask for any of them by name, and the
agent turns the name into a call:

```text
> turn this photo into a 5 s clip, slow dolly in
  run(preset: "motion-dolly-in", inputs: {image: "photo.jpg", duration: 5})
```

<table>
<tr><td align="center" width="25%"><img src="docs/gallery/loops/motion-dolly-in.webp" alt="Dolly In: The camera performs a smooth, steady dolly in toward the subject, gradually tightening the framing" width="100%"><br><b>Dolly In</b><br><sub><code>motion-dolly-in</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/motion-crane-up.webp" alt="Crane Up: The camera cranes up smoothly, rising above the subject to reveal the scene from above" width="100%"><br><b>Crane Up</b><br><sub><code>motion-crane-up</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/motion-fpv-drone.webp" alt="FPV Drone: Fast FPV drone flight diving and banking through the scene, then racing past the subject" width="100%"><br><b>FPV Drone</b><br><sub><code>motion-fpv-drone</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/motion-bullet-time.webp" alt="Bullet Time: Bullet time: the action freezes in mid-air while the camera sweeps around the subject in a fast arc" width="100%"><br><b>Bullet Time</b><br><sub><code>motion-bullet-time</code></sub></td></tr>
<tr><td align="center" width="25%"><img src="docs/gallery/loops/effect-sand-storm.webp" alt="Sand Storm: A powerful wall of sand sweeps through the scene, swirling dust engulfing the subject as visibility drops" width="100%"><br><b>Sand Storm</b><br><sub><code>effect-sand-storm</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/effect-levitation.webp" alt="Levitation: The subject slowly levitates off the ground, floating weightlessly" width="100%"><br><b>Levitation</b><br><sub><code>effect-levitation</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/effect-outfit-switch.webp" alt="Outfit Switch: The subject spins and their outfit instantly switches to a completely different look with a flash of light" width="100%"><br><b>Outfit Switch</b><br><sub><code>effect-outfit-switch</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/effect-disintegration.webp" alt="Disintegration: The subject disintegrates into thousands of particles of dust that blow away in the wind" width="100%"><br><b>Disintegration</b><br><sub><code>effect-disintegration</code></sub></td></tr>
<tr><td align="center" width="25%"><img src="docs/gallery/loops/app-relight.webp" alt="Relight: Change the lighting of any photo" width="100%"><br><b>Relight</b><br><sub><code>app-relight</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/app-product-360.webp" alt="Product 360: Spin your product on a turntable" width="100%"><br><b>Product 360</b><br><sub><code>app-product-360</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/app-3d-figure.webp" alt="3D Figure: You as a collectible figurine, with box" width="100%"><br><b>3D Figure</b><br><sub><code>app-3d-figure</code></sub></td><td align="center" width="25%"><img src="docs/gallery/loops/app-restore-photo.webp" alt="Restore Photo: An old print back sharp and clean, with the same faces" width="100%"><br><b>Restore Photo</b><br><sub><code>app-restore-photo</code></sub></td></tr>
</table>

**Before and after** `(☞ﾟヮﾟ)☞` what went in, and what came out.

<table>
<tr><td align="center" width="50%"><img src="docs/gallery/examples/app-melting-doodle/1/in-image.webp" alt="Melting Doodle, before" width="48%"> <img src="docs/gallery/examples/app-melting-doodle/1/out.webp" alt="Melting Doodle, after" width="48%"><br><b>Melting Doodle</b> <sub><code>app-melting-doodle</code></sub></td><td align="center" width="50%"><img src="docs/gallery/examples/app-comic-book/1/in-image.webp" alt="Comic Book, before" width="48%"> <img src="docs/gallery/examples/app-comic-book/1/out.webp" alt="Comic Book, after" width="48%"><br><b>Comic Book</b> <sub><code>app-comic-book</code></sub></td></tr>
<tr><td align="center" width="50%"><img src="docs/gallery/examples/effect-act-natural/1/in-image.webp" alt="Act Natural, before" width="48%"> <img src="docs/gallery/examples/effect-act-natural/1/out.webp" alt="Act Natural, after" width="48%"><br><b>Act Natural</b> <sub><code>effect-act-natural</code></sub></td><td align="center" width="50%"><img src="docs/gallery/examples/app-renaissance/1/in-image.webp" alt="Renaissance, before" width="48%"> <img src="docs/gallery/examples/app-renaissance/1/out.webp" alt="Renaissance, after" width="48%"><br><b>Renaissance</b> <sub><code>app-renaissance</code></sub></td></tr>
</table>

<p align="center"><a href="GALLERY.md"><b>See all of it in the gallery →</b></a><br>
<sub>500 presets, 316 templates, 30 film looks, 27 FX tools and 193 worked examples: 1607 pictures in all.</sub></p>

<a id="duet"></a>
## ( ˘▽˘)っ♨ Inside Claude Duet

A walk-through in eight scenes of the harness as a connector in a proactive agent: Duet sees new product photos,
`find`s a recipe your GPU can run, asks before `prepare` downloads anything, picks a preset, `run`s and `check`s the
job, and puts the clips in tomorrow's brief. Open
[the Duet page](https://saitec.github.io/do-it-comfy/duet/) (or `docs/duet/index.html` locally).

<p align="center"><a href="https://saitec.github.io/do-it-comfy/duet/"><img src="docs/duet/poster.webp" alt="Duet's thread: the harness's find tool lists four image-to-video recipes against a 24 GB GPU; LTX-2 is marked too big" width="760"></a></p>

It is a concept: Duet works from the cloud, so your ComfyUI has to be reachable, [set up as above](#connect).

<a id="why"></a>
## (¬‿¬) Why

Agents are good at deciding what to make and bad at wiring nodes. Agents that build graphs node by node fail on the
details: frame counts off the model's grid, sizes the model wasn't trained on, a missing loader. The harness ships
graphs that already rendered on a GPU. The agent only fills in their inputs, and the harness keeps every value
inside what the model was tested with.

```text
  node by node                              with the harness
  ────────────                              ────────────────
  agent wires ~30 nodes            ✗        agent fills 3 named inputs          ✓
  frames: 80  (off Wan's 4n+1)     ✗        duration: 7.3  →  frames: 117       ✓
  1000×563  (never trained)        ✗        "21:9", "720p" →  1280×544          ✓
  forgets the VAE loader           ✗        graph already rendered on a GPU     ✓
```

<a id="install"></a>
## ⊂(◉‿◉)つ Install

<img align="right" src="assets/critters/squirrel.gif" width="112" alt="Stash, the clay squirrel, holding an acorn">

**1. Add the node pack to ComfyUI.** Restart ComfyUI after.

```bash
cd ComfyUI/custom_nodes
```

```bash
git clone https://github.com/saitec/do-it-comfy
```

The MCP server is now at `http://127.0.0.1:8188/harness/mcp`, and a **Harness** tab sits in the ComfyUI sidebar.
From that tab you can copy the address, browse recipes and open any recipe on the canvas.

**2. Connect your agent.** Pick one (cloud agents: [see above](#connect)):

| Agent | How |
|---|---|
| Claude Code, with skills | `/plugin marketplace add saitec/do-it-comfy`, then `/plugin install do-it-comfy@do-it-comfy` |
| Claude Code, MCP only | `claude mcp add --transport http comfyui http://127.0.0.1:8188/harness/mcp` |
| Any MCP client (HTTP) | URL `http://127.0.0.1:8188/harness/mcp` |
| Any MCP client (stdio) | `uvx --from git+https://github.com/saitec/do-it-comfy do-it-comfy --comfy http://127.0.0.1:8188` |

The stdio server talks to any ComfyUI from outside, so it works without step 1. It can also read local files and save
results to disk. The Claude Code plugin uses it, so it needs [uv](https://docs.astral.sh/uv/); set `COMFYUI_URL` if
ComfyUI isn't on `127.0.0.1:8188`.

Codex (`~/.codex/config.toml`):

```toml
[mcp_servers.comfyui]
command = "uvx"
args = ["--from", "git+https://github.com/saitec/do-it-comfy", "do-it-comfy"]
```

<a id="use-it"></a>
## (⌐■‿■) Use it

Ask for what you want: *"make a 5 second clip of this photo with a slow dolly in"*. The agent runs the loop:

```text
   find ─────▶ describe ─────▶ prepare ─────▶ run ─────▶ check
    │             │               │             │          │
  recipes      inputs,         downloads     a job id    files, or why it
  that fit     models,         (you say OK)              failed and the fix
  your GPU     licence
```

```text
find(does: "i2v", max_vram_gb: 24)                 → wan22-i2v-14b, ...  (and your GPU: 24 GB)
describe(recipe: "wan22-i2v-14b")                   → inputs, models, licence; setup: ready_to_run
run(preset: "motion-dolly-in", inputs: {image: "./photo.jpg", duration: 5}) → job
check(job, wait: 300, save_to: "./out")             → done: ./out/..._00001_.mp4
```

The same tools work from a shell, which is handy for scripts and for checking a setup:

```bash
uvx --from git+https://github.com/saitec/do-it-comfy do-it-comfy find image to video --vram 16
```

```bash
uvx --from git+https://github.com/saitec/do-it-comfy do-it-comfy run flux1-schnell-t2i prompt="a red fox in fresh snow" aspect_ratio=16:9 --wait 300 --save ./out
```

<a id="the-tools"></a>
### The tools

| | Tool | What it does |
|---|---|---|
| `(・・ )?` | `find` | Search recipes by job (`does`: `t2i`, `edit`, `i2v`, `t2v`, `upscale-video`, `music`, `tts`, `image-to-3d` ...) or words. Filters by VRAM and reports the GPU. |
| `(｀・ω・´)` | `describe` | One card: inputs as JSON Schema, required inputs, outputs, models, node packs, licence, test status, and whether this ComfyUI has everything. |
| `(っ˘ω˘ς )` | `prepare` | What's missing, with download links and install commands. `download: true` fetches the models into ComfyUI's folders (node pack only; ask the user first). |
| `ᕕ( ᐛ )ᕗ` | `run` | Queue a recipe or a preset. Media inputs take a `data:` URL, a file in ComfyUI's input folder, or a local path (stdio). Returns a job id, or waits. |
| `( •̀ω•́ )✧` | `check` | Queued (and the place in the queue), running, done with outputs, or failed with the reason and a fix. Can save files and cancel jobs. |
| `(☆▽☆)` | `presets` | Browse motions, effects and apps; run one with `preset: <id>`. |

Inputs that save the agent work:

- `aspect_ratio` (`"16:9"`, `"auto"`) and `resolution` (`"480p"` ... `"1080p"`, `"1K"`, `"2K"`) set width and height on
  the model's trained sizes and grid, within its limits. `"auto"` takes the input picture's shape.
- `duration` in seconds sets `frames` on the model's frame grid (4n+1 for Wan, 8n+1 for LTX).
- `seed` is random unless given. `loras` attaches extra LoRAs after the model loaders.

<a id="recipe-cards"></a>
## ᕦ(ò‿ó)ᕤ Recipe cards

<img align="right" src="assets/critters/mouse-sniff.gif" width="112" alt="Squeak, the clay mouse, sniffing the air">

Each recipe is a folder: `recipes/<id>/workflow.json` (the ComfyUI API graph) and `recipes/<id>/recipe.json` (the card).

```text
  recipes/wan22-i2v-14b/
  ├── workflow.json   ← the ComfyUI API graph, unchanged
  └── recipe.json     ← the card: inputs, limits, models, licence, test result
```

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

- `ready` `(＾▽＾)`: passed the GPU test and runs from its inputs alone (187).
- `needs-glue` `(・_・;)`: Fuobe rewrites the graph in code before it runs, for example by expanding captions or using
  MiniMax H3's canvas rules (76). The harness lists these but refuses to run them.
- `untested` `(¬_¬)`: didn't pass the GPU test (21).

Browse them all in [`recipes/`](recipes/), or in one file: [`recipes/index.json`](recipes/index.json).

<a id="security"></a>
## (╯°□°)╯ Security

- The MCP route refuses browser requests from other sites (it checks `Origin`), so a web page can't drive your GPU.
- Set `HARNESS_TOKEN` in ComfyUI's environment to require it on `/harness/mcp`. Do this whenever ComfyUI listens
  beyond localhost. The token can come as `Authorization: Bearer <token>`, `X-API-Key`, `X-Harness-Token`, or `?key=`
  for clients that take only a URL (a token in a URL can end up in logs, so use a header where you can).
- Tunnelling ComfyUI publishes all of it. Put [`deploy/Caddyfile`](deploy/Caddyfile) in front so only `/harness/mcp`
  and `/harness/status` get through.
- Over HTTP, media inputs are data URLs or names of files already in ComfyUI's input folder. Paths and web URLs are
  refused. Only the stdio server, which runs as you on your machine, reads local paths.
- Agents only set values a card declares. They can't add nodes or edit the graph.
- `prepare` downloads only the links on the card, into ComfyUI's model folders.

<a id="licences"></a>
## (｡•̀ᴗ-)✧ Licences

The code is MIT. Recipes, presets, the sizing rules and every gallery picture come from
[Fuobe](https://github.com/workingprototype/Fuobe) (MIT): see [NOTICE.md](NOTICE.md). Every model has its own licence, shown on its card. Some limit commercial use, and
MiniMax H3's licence excludes the US, EU, UK and South Korea. This is an independent project, not made or endorsed
by Comfy Org, Anthropic, xAI or Meta.
The clay critters (Purl, Sloo, Boof, Squeak, Fin, Stash, the hen and the lizard) are from the
[Sloosh design system](https://sloosh-design-system.tech-9ce.workers.dev/critters) and are not covered by the MIT licence.

<a id="develop"></a>
## ( ˘ω˘ ) Develop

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

To rebuild the gallery pictures (needs Pillow and ffmpeg):

```bash
python scripts/build_gallery.py ../Fuobe
```

The recipe cards are the one source of truth. `recipes/index.json`, `GALLERY.md`, the presets' `ready` flags and
every count quoted in this README, `pyproject.toml` and the pages are generated from the cards, `presets/` and
`docs/gallery/gallery.json`. After changing any of those, run:

```bash
python scripts/sync.py
```

The tests fail if anything is out of date (`python scripts/sync.py --check`).

The pages in `docs/duet/` and `docs/connect/`, and the GIFs in `docs/stages/`, are built from `site/`: see
[site/README.md](site/README.md).

<p align="center"><sub><code>( ˘ ³˘)♥</code> made for agents that make things</sub></p>
