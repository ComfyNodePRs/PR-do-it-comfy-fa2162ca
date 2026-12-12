---
name: ad-multiplier
description: Turn one winning video ad into testable variants (a new hook, a new CTA, a new setting, subject or product) while keeping the original's timing, structure and audio. Use when the user has a 4-30 s video ad and asks for A/B versions, new hooks, or the same ad with another product.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Ad Multiplier

Keep what already works in the ad. Change one thing per batch, so each result can be tested.

## Pick the axis (one per batch)
| Variant | What changes | How |
|---|---|---|
| Whole ad | scene, style, subject or product | redraw the ad video-to-video |
| Hook | the first 2-4 s | a new opening clip, joined before the ad |
| CTA | the last 2-4 s | a new closing clip, joined after the ad |

Whole-ad variants are not mixed with hook or CTA variants. Hook and CTA can be combined.

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result to the next step, `check(job, save_to: <folder>)` and give the saved path as the next
input (stdio server), or a data: URL. Web URLs are not accepted as inputs.

## Whole-ad variants
1. Grab the first frame: `find(does: "frame")`.
2. Change that frame: `find(does: "edit")`. Describe the change exactly: "same framing and pose;
   the creator now stands in a sunny kitchen; the bottle is green".
3. Carry it through the ad: `find(does: "v2v")` and pick a restyle recipe that takes the video
   plus a restyled first frame (e.g. `video-restyle-wan22-fun-vace`). These work on short
   segments (about 5 s): cut longer ads with `trim`, restyle each part, join with `concat`.
4. Put the original sound back with `mux` (a replace recipe) if the result is silent.

To swap a person or product through the whole ad, also try `find(does: "video-character-swap")`
or `find(does: "video-swap")`. Read the licence first (see below).

3-5 variants per batch. Test at `resolution: "480p"`, render the winners at 720p or 1080p.
Give the winner's seed again when re-rendering it, so it stays the same take.

## Hook and CTA variants
1. Get the frame: `frame` on the ad (the first frame for a hook; the default is the last frame,
   for a CTA).
2. Optional: `edit` the frame into the new hook or CTA moment.
3. Animate it: `find(does: "i2v")`, `duration: 3`. One clear action: "the bottle tips and
   spills in slow motion" or "she holds the box up to camera and smiles".
4. Join: `find(does: "concat")`. Some concat recipes keep one clip's sound (the card says which):
   for [new hook, ad] keep the ad's sound starting where the hook ends; for [ad, new CTA] keep the
   ad's sound from the start. Plain concat recipes drop sound: `mux` it back after.

Hook ideas: the result first, the product mid-action, a pattern interrupt (an unexpected object,
a fast push-in), a question the ad answers. Browse `presets(kind: "motions")` for camera moves.

## Hand-off
- Name each variant by what changed ("Hook B - the spill") so the user can track it in the ad
  manager.
- Open every output (view URL or saved file) before handing it over: product undistorted, no
  garbled text, no jump at the join.
- Offer captions, and 1:1 or 4:5 cuts (video-repurposer).

## Licences
Ads are commercial work: check each card's `licence` before the run. Some recipes are
non-commercial. MiniMax H3 recipes are not licensed in the US, the EU, the UK or South Korea.
