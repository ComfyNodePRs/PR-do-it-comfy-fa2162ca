---
name: brand-asset-creation
description: Create logos and a brand kit from scratch or from the user's existing logo - logo concepts, palette, typography direction, a one-page brand board, a vector logo, and branded mockups (merch, packaging, signage, social templates). Use for a new brand identity, a logo, a palette, a brand board, or branded mockups.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Brand Asset Creation

## 1. Brief (one compact question if needed)
Name, what the business does, audience, 3 personality words (calm, premium, playful), colours to
use or avoid, and where the logo lives (app icon, signage, packaging). If the user already has a
logo, start from it. Never redraw an existing logo unless asked.

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 2. Logo concepts
- 4 directions, one `run` each: a wordmark, a lettermark or monogram, a symbol plus wordmark
  lockup, and an emblem or badge.
- `find(does: "t2i")` and prefer a recipe known for clean lettering (the card title or notes
  say so). `aspect_ratio: "1:1"`.
- Prompt: "flat vector logo for <name>, <direction>, <personality words>, plain white
  background, flat colours, simple shapes, strong silhouette, the name spelled exactly
  \"<Name>\", no mockup, no other text".
- Open each result. Reject any with a misspelled name. Re-run with a new seed for more takes.

## 3. Vector
Turn the chosen logo into an SVG: `find(does: "vectorize")`. Flat colours and clean edges trace
best; remove the background first (`bg-remove`) if it is not plain.

## 4. The kit
- **Palette.** 1 primary, 1 secondary, 2 neutrals, 1 accent, with HEX codes and where each is
  used. `find(does: "palette")` can render images held to given HEX colours.
- **Typography.** A heading and a body typeface direction (free Google Fonts names when
  possible).
- **Brand board.** One 16:9 image with the logo, palette swatches with HEX labels, type samples
  and 2 example applications: `edit` with the logo as the input image.
- Write the palette, fonts and the 3 personality words into a short brand note the user keeps,
  and reuse its words in every later prompt so jobs stay on brand.

## 5. Applications
Mockups with `edit` and the logo as the input: business card, tote bag, storefront sign, app
icon, packaging, a social post template. Say "place the logo from the image exactly as it is,
undistorted". For two inputs at once (logo plus a product photo), pick an edit recipe whose
card takes a second image.

## Checks
Open every result: the name spelled right, the logo not warped, colours as specified. Redo
failures with a stronger "exactly as in the image" instruction.

## Licences
A logo is commercial work. Check each card's `licence`; prefer permissive recipes (Apache-2.0,
MIT). Some text-strong models are non-commercial.
