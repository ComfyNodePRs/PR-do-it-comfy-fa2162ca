---
name: cinematic-video-prompter
description: Decide the scene, then write a production-safe prompt for a single cinematic video clip on local open models (Wan, LTX, HunyuanVideo) - subject, action in time order, camera, lens, light, mood, sound - and pick the recipe, start frame, duration and resolution so the clip comes out right the first time. Use when the user wants one cinematic clip, asks for help writing a video prompt, or a previous take came out wrong.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Cinematic Video Prompter (CINEDANCE)

Local video models follow clear, time-ordered direction. They do best with one subject, one or
two actions, and one camera move per clip.

## CINEDANCE: the order of a good prompt
1. **C**haracter: who, wearing what, one distinctive detail. Same words every time they appear.
2. **I**ntention: what they want in this moment (it shapes the acting).
3. **N**arrative action: what happens, in order: "first..., then...". One clear action per 3-4 s.
4. **E**nvironment: place, time of day, weather, props.
5. **D**irection: camera move and framing over time: "starts wide, slow dolly-in to a close-up".
6. **A**tmosphere: light (key direction, colour temperature, practicals), palette, mood.
7. **N**oise: ambience, effects, a short line of dialogue in quotes (only for recipes that make
   sound).
8. **C**raft: lens and film look: "40mm anamorphic, shallow depth of field, light grain".
9. **E**xclusions: in `negativePrompt` when the card has it: "text, watermark, extra people,
   warped hands, flicker".

## Harness flow
`find(does: "i2v" | "t2v" | "flf2v", max_vram_gb: <the GPU's VRAM, which find reports>)`, then
`describe` the pick: its default length and frame rate, whether it makes sound (the title says
"+ Audio"), whether it takes `negativePrompt`, its licence, and whether this ComfyUI has
everything. `prepare` if needed (ask before `download: true`), then `run` and `check`.

## Pick the route
- **Start frame (`i2v`)**: the most reliable way to lock the look and the character. Make the
  still first (`t2i` or `edit`), check it, then animate it. Prefer this for anything demanding.
- **Text only (`t2v`)**: fine for atmosphere, landscapes and simple action.
- **First and last frame (`flf2v`)**: when the clip must end on a given picture (a transition, a
  reveal, a match cut).
- **Named camera moves**: `presets(kind: "motions")` has 108 tuned moves (dolly, crane, orbit,
  FPV, crash zoom). `run` with `preset: <id>` and your scene in `prompt`. A camera-control recipe
  (`find(does: "camera-motion")`) is another route.
- Fast "lightning" or 4-step variants are good for drafts; render the keeper on the full recipe.

## Settings
- `duration`: about 5 s for one action, up to the recipe's tested length for two beats. Don't
  pack 3 actions into 5 s. Longer pieces are several clips (short-film).
- `aspect_ratio`: "16:9" cinematic, "9:16" social. With a start frame, make the still in the
  same ratio.
- `resolution`: "480p" for drafts, "720p" for finals; go higher only if the card was tested there.
- Seed: random unless given. Note the seed of a good take; reuse it while you tweak the prompt.
- No sound from the recipe? Add it after with `v2a` (sound from the picture) or `music`, then `mux`.

## Production safety
Avoid real public figures, logos the user doesn't own, and graphic violence: rephrase to the
intent. Name the most likely failure before running (fast hands, crowd faces, text on signs,
water and fire physics) and simplify it: fewer people, slower action, no readable signs.

## Deliver
Show the final prompt in a short block with the recipe and settings, then run. After `check`,
watch the clip: if it drifts, shorten the action, slow the camera, or move to a start frame.

## Licences
Check the card's `licence` for commercial work. LTX-2 recipes carry a revenue threshold; MiniMax
H3 recipes are not licensed in the US, the EU, the UK or South Korea.
