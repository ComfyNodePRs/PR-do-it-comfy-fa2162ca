---
name: image-repurposer
description: Adapt an existing creative image for every platform - extend it to new aspect ratios without cropping the subject, build a platform pack, swap text or an offer inside the image, translate in-image text, or swap the subject of a master template. Use only when the user supplies an image and wants it adapted, not for new images from scratch.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Image Repurposer

The original is the source of truth: keep the subject, the layout logic, the brand colours and
the type style. Only the frame, the language or the swapped element changes.

## Platform sizes
| Platform | Ratios |
|---|---|
| Instagram feed | 4:5, 1:1 |
| Stories, Reels, TikTok, YouTube Shorts | 9:16 |
| YouTube thumbnail, X post, LinkedIn post | 16:9 |
| Pinterest | 2:3 |
| Facebook and LinkedIn feed | 1:1, 4:5 |

For "a pack for every platform", make 9:16, 4:5, 1:1 and 16:9.

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## Resizing without cropping the subject
- `find(does: "outpaint")`. These recipes add canvas on given sides and fill it; `describe`
  shows how the padding is set. Work out the padding from the source size and the target ratio,
  and split it between the sides so the subject stays where it reads best.
- Prompt: "continue the background naturally; keep everything already there unchanged".
- Going much taller (16:9 to 9:16) leaves the headline in the middle. Outpaint first, then an
  `edit` pass: "move the text block to the top third, same font, size and colours".
- Shrinking a ratio (16:9 to 1:1) may need a crop instead; say which part you would cut.
- `presets(kind: "apps", query: "expand")` has a tuned expand preset.

## Text swaps and localisation
- `find(does: "edit")`. Quote the old and the new text exactly: "Replace the headline
  \"Summer Sale\" with \"Soldes d'ete\", same font, size, colour and position; change nothing
  else." One run per language.
- Translate the copy yourself first. Keep brand names, and change currency or units only if the
  user says so. A `translate` recipe also works for long copy.
- Long translations run longer (German and French about 20%): shorten the line or allow a
  smaller size.

## Subject swaps (master template)
Pick an edit recipe whose card takes a second image. The template first, the new product or
person second: "Replace the product in the first image with the product from the second image,
matching the light and perspective; keep the layout, text and background."

## Check (open every output)
Reject takes where text changed, got misspelled, or the subject was cropped or altered. Seams
in extended areas: redo with a new seed. Name each file's platform and ratio in the reply.

## Licences
Creatives are usually commercial. Check each card's `licence`: several edit, inpaint and
outpaint recipes are non-commercial (for example the Qwen-Image 2.1 family), and FLUX.1 [dev]
based recipes come with BFL's non-commercial licence terms. When a card's licence is empty,
look up the model before commercial use.
