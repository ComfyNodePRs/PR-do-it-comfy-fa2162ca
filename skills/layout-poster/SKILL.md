---
name: layout-poster
description: Plan a poster, ad, flyer, menu or cover as a layout of boxes (headline, product, price, button) with the exact words, and render it with an image recipe that reads box layouts (MOSS-Image) or as positioned words on other text-capable recipes. Use when the words and the subject must land in given places, or the user asks for a layout.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Layout Poster

Turn the idea into a layout: one box per thing to place, each with what it looks like, and the
exact words for text boxes. A model that reads layouts then draws each thing in its box.

## 1. Decide the deliverable
- Use a layout when exact text placement, a poster, several panels or fixed positions matter.
  An ordinary scene needs only a good prompt: skip the layout then.
- Keep the user's subject, counts, style and words verbatim (spelling, capitals, punctuation,
  language). Write real copy, never "headline here". Don't invent dates, prices or addresses;
  ask only when a missing fact changes the picture a lot.

## 2. Pick the canvas
The size the user gives; with only a ratio, pixels of that shape; otherwise 1024x1024, or
768x1024 (3:4) for a poster. Both sides multiples of 16, at most 2048.

## 3. Write the draft (top-left pixel boxes)
- A `caption` for the whole picture: subject, setting, medium, light, palette, mood.
- Usually 3-6 items. Each has a `label` (`text`, `object` or `character`), a `caption` (what it
  looks like) and a box `[x_min, y_min, x_max, y_max]` in pixels from the top-left corner.
- A text item also has `text`: the exact words, `\n` for a line break. Its caption describes the
  lettering (size, weight, colour, typeface style).
- A box is a placement, not a border to draw. Items may overlap (text on an object).
- Check every string fits its box at that size: a long line needs a wide box. Make the layout
  bigger or simpler rather than dropping words.

## Harness flow
`find(does: "t2i", max_vram_gb: <the GPU's VRAM, which find reports>)`, then `describe` the pick.
A recipe that reads layouts says so in its title or notes (e.g. `moss-image-t2i`: "plain words
or a layout of boxes"). `prepare` if something is missing (ask before `download: true`), then
`run` and `check`.

## 4. Render on a layout recipe (MOSS-Image)
MOSS-Image reads a compiled layout as its prompt: boxes from the canvas centre, y before x.
Convert each box with W, H = canvas size:
`[y_min - H/2, x_min - W/2, y_max - H/2, x_max - W/2]` (H/2 and W/2 rounded down).
Pass the compiled JSON as `prompt`, and set `width` and `height` to the canvas (not
`aspect_ratio`), so the boxes match. Example, a 768x1024 sale poster:

```json
{"summary":{"meta":["poster","graphic design"],"canvas":"single","caption":"A warm autumn sale poster for a small candle shop: three lit soy candles on a wooden table, soft amber light, cream and rust palette, calm and cosy."},
 "items":[
  {"label":"text","caption":"Large bold cream serif headline with generous spacing","text":"Autumn Glow","bbox":[-464,-320,-312,320]},
  {"label":"text","caption":"Rust-red rounded tag with bold white letters","text":"30% OFF","bbox":[-296,-128,-216,128]},
  {"label":"object","caption":"Three lit soy candles in amber glass jars on a worn oak table, soft glow","bbox":[-192,-272,336,272]},
  {"label":"text","caption":"Small cream sans-serif line, easy to read","text":"Hand-poured in Leeds","bbox":[368,-192,432,192]}],
 "bbox_coord_space":"abs_centralized","bbox_format":"yxyx"}
```

(Top-left boxes were: headline [64,48,704,200], tag [256,216,512,296], candles
[112,320,656,848], line [192,880,576,944].) Keys in this order; `canvas` is `single`,
`multi_panel` or `collage`. With no boxes, the caption alone is the prompt.

## 5. Render on other recipes
Recipes that don't read layouts take positions as words: "the headline \"Autumn Glow\" across
the top fifth in large cream serif letters; a rust tag reading \"30% OFF\" below it; ...". Quote
every string and end with "no other text".

## Before and after running
- Show the user the boxes in words (what goes where) before the run.
- Layouts are experimental: boxes guide the picture, they don't pin it. Open the result, check
  every string letter by letter and the placement; redo with a new seed, or larger boxes for
  text that came out cramped.

## Licences
Check the card's `licence` for commercial use (MOSS-Image is Apache-2.0).

---
Adapted from OpenMOSS MOSS-Image, `skills/moss-image-prompt-enhancer/SKILL.md` and
`references/layout.md` at commit 2b46b1e0e13b5aaec253879e0d006a42564b8b27
(https://github.com/OpenMOSS/MOSS-Image), via Fuobe's layout-poster skill. Copyright OpenMOSS.
Licensed under the Apache License, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).
Changed: rewritten for Harness for ComfyUI; the agent compiles the layout itself; shortened.
