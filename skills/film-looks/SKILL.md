---
name: film-looks
description: Write photo prompts that give a picture a film or camera look - night colour film, slide, black and white, tintype, instant film, a movie still, toy and odd cameras, colour grades, light leaks, double exposure - for text-to-image recipes such as MOSS-Image, or as a regrade of an existing photo. Use when the user wants an analogue, vintage, black-and-white, instant-print or lo-fi camera look.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Film Looks

A look is a description of what the film or camera does to the picture. Brand and stock names
do little; the visible effects do the work.

## Harness flow
`find(does: "t2i", max_vram_gb: <the GPU's VRAM, which find reports>)` for a new picture, or
`find(does: "edit")` to regrade a photo the user gives. `describe` the pick: a `negativePrompt`
input means you can push the opposite look out; turbo or distilled recipes often have none, so
describe the look in positive words only. `prepare` if something is missing (ask before
`download: true`), then `run` and `check`. MOSS-Image (`moss-image-t2i`, Apache-2.0) handles
photographic looks well.

## 1. Write the scene
- Plain prose, whole sentences. No tag lists.
- The subject first: who, hair, face, outfit (materials and cut), the place, the light.
- Pin the pose: where they stand or sit, where the hands and weight are, where they look. The
  same pose and seed keep the subject steady while the user tries several looks.
- Name only what should be in the picture. What should not be there goes in `negativePrompt`.

## 2. Wrap the scene in the look
Say the look first, then the scene, then the look again in a few words. Put the opposite look in
`negativePrompt` ("flat even daylight, HDR, clean digital look, oversharpened"), plus colours
the look could paint onto walls or clothes ("orange walls").

| Look | Words that make it |
|---|---|
| Night colour film | cool blue-teal shadows, warm orange highlights, a soft red glow around every light, fine grain, deep inky blacks |
| Muted chrome | muted, slightly desaturated colour, cool greens, soft contrast, gentle highlight roll-off, fine grain |
| Vivid slide | saturated punchy colour, deep blue skies, rich contrast, dark shadows, crisp detail |
| Cross-processed | shifted colours, yellow-green highlights, cyan shadows, high contrast, grain |
| B&W grainy 400 | black and white, strong visible grain, rich midtones, contrasty |
| B&W fine grain 100 | black and white, very fine grain, smooth tones, wide tonal range, sharp |
| B&W pushed 3200 | black and white, coarse heavy grain, crushed blacks, harsh contrast, gritty |
| Sepia | warm brown monochrome, faded highlights, soft contrast |
| Tintype | monochrome on dark metal, silvery greys, dark vignette, shallow focus fall-off, small blemishes at the edges |
| Vintage instant | soft focus, faded pastel colour, lifted blacks, warm cast, slight vignette, a white print border |
| Expired instant | strong colour shifts, blotchy chemical stains, washed-out patches |
| Movie still | widescreen frame, soft highlight roll-off, natural skin, motivated practical light, gentle grain |
| Super 8 | home-movie look, heavy grain, soft focus, warm faded colour, dark rounded corners |
| Toy camera | heavy dark vignette, blurry edges, sharp centre, saturated colour, light leaks |
| Pinhole | soft everywhere, deep vignette, motion blur on anything moving |
| Disposable flash | direct on-camera flash, hard shadow behind the subject, bright foreground, dark background |
| 2000s digicam | small-sensor digital, harsh flash, blown highlights, noisy shadows, slightly oversharpened |
| Teal and orange | teal shadows, orange skin tones, high-contrast grade |

## 3. Rules that matter
- **Black and white:** name no colours anywhere. Hair is fair or dark, eyes light or dark,
  jewellery metal. Colour words leak back in.
- **Overlays** need what and where: "a warm orange light leak from the right edge", "a faint
  city skyline across the left half of the frame" (double exposure).
- **Dark slide looks** need "underexposed, low-key" to keep their depth.
- **Regrading a photo** (`edit`): "Regrade this photo as <look words>; keep the people, pose,
  framing and every detail unchanged." `presets(kind: "apps", query: "grad")` has a tuned
  colour-grading preset.

## 4. Check
Open the result: the look visible but the subject intact, no colour in black and white, no look
colour painted onto objects. Try 2-3 looks on the same seed and let the user pick.
