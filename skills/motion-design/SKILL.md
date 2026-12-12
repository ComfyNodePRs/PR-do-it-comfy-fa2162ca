---
name: motion-design
description: Make motion-design reels in five modes - abstract loops, high-energy kinetic graphics, animated typography, animated infographics, and product-only commercials - from a brief, a style reference, product photos or a storyboard, on local video models. Use for a motion-graphics video, kinetic typography, an animated infographic, an abstract loop, or a product reel without people; not for live-action stories (short-film) or editing existing footage.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Motion Design

Local video models are good at graphic motion, light sweeps and smooth transitions, and weak at
drawing readable text while it moves. So: design every frame that carries words as a still
first, then animate it.

## Pick one mode
| Mode | Prompt shape |
|---|---|
| Classic | abstract shapes, gradients, loops; "seamless loop, smooth easing" |
| High motion | fast moves, whip transitions, beat-driven; name the tempo |
| Typography | the exact words in quotes, one phrase per beat, the type style |
| Infographic | the numbers and labels in quotes, chart type, build-up order |
| Product reel | the product photo as reference, macro moves, light sweeps, no people |

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## Build
1. **Beats.** Write 3-6 beats, each with its on-screen text (4 words or fewer), the motion, the
   transition into the next, and its length (2-5 s).
2. **Key frames.** One still per beat:
   - type and infographic beats: `t2i` with a recipe known for text (quote the words, "no other
     text"), or a layout (layout-poster) when positions matter;
   - product beats: `edit` with the product photo ("keep the product exactly as in the photo");
   - abstract beats: `t2i`, or `t2v` straight away.
   Keep one style line (palette, shapes, material, light) in every prompt. Open each still and
   check the words before animating.
3. **Animate.**
   - `i2v` from each key frame: motion around the words, not through them ("the letters stay
     still and sharp; light sweeps across; particles drift in the background; slow push-in").
   - `flf2v` between two key frames gives a designed transition (shape morph, wipe, zoom-through).
   - `presets(kind: "effects")` and `presets(kind: "motions")` have tuned moves and effects.
   - Abstract loops: `flf2v` with the same image as first and last frame closes the loop.
4. **Join:** `concat` (2-4 clips per run; join in groups).
5. **Music:** `find(does: "music")` with the tempo ("128 bpm electronic, punchy, instrumental"),
   `duration` = the reel; put it on with `mux`. Cut beat lengths to the tempo: at 120 bpm one
   bar is 2 s.

## Check
Watch every beat: the words still correct after motion, no warping letters, transitions on the
beat. If text breaks, shorten it, reduce the motion, or keep the text frame static
(`still-motion` gives a clean push-in with no model).

## Licences
Check each card's `licence` for commercial work. MiniMax H3 recipes (strong at graphic motion,
listed with `include_unready: true` when not yet runnable) are not licensed in the US, the EU,
the UK or South Korea.
