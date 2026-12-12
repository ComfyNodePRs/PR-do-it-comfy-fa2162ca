---
name: amazon-listing-images
description: Build a compliant marketplace listing image set from the user's product photo - the main image on pure white, secondary images (lifestyle, benefits, dimensions, in the box, detail) and A+ modules. Use for Amazon, Etsy, eBay or Shopify listing images, "main image", "secondary images" or "A+ content".
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Marketplace Listing Images

## Main image rules (breaking them gets a listing suppressed)
- Pure white background (RGB 255, 255, 255). The product fills about 85% of a square frame.
- Only the product that is sold: no props, added text, badges, watermarks or borders.
- The real product, photographed look, accurate colour. No illustration.
- At least 1600 px on the long side.

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## The set (7 images)
1. **Main.** If the photo has a background, cut it out first (`find(does: "bg-remove")`), then
   place it on white with a soft contact shadow (`find(does: "edit")`). A product-shot edit
   recipe is a good fit (e.g. `product-shot-qwen-edit-2509`). 1:1.
2. **Lifestyle.** The product in use by its target customer, in a believable setting. 1:1.
3. **Key benefits.** The product with 3 short callouts and simple icons ("Leak-proof",
   "BPA-free", "Keeps cold 24 h"). Quote each callout exactly in the prompt.
4. **Dimensions.** Clean dimension lines with the real measurements. Ask for them if unknown.
   Never invent numbers.
5. **In the box.** Everything included, flat-lay, labelled.
6. **Detail or material.** A macro of the texture or the mechanism.
7. **Comparison or social proof.** "Ours vs. ordinary" or a rating card, only with claims the
   user gave.

Always pass the product photo to an `edit` recipe, so the product stays exact. Use `t2i` only
for backgrounds or icons with no product in them. For text-heavy infographics, an edit or t2i
recipe known for text is best; if words come out garbled, render the image with empty space for
the callouts and let the user set the type in their editor.

## Prompting each image
"Keep the product exactly as in the photo: same shape, colours, label and logo, undistorted" →
the set → the light → the camera → "commercial product photography, no other text".

## Size
Most image recipes take `aspect_ratio: "1:1"` and `resolution: "2K"`. If a result is under
1600 px, enlarge it with `find(does: "upscale-image")`.

## A+ modules (if asked)
A 970x600 banner (about 16:10) with the brand story, a 4-up feature row of 1:1 tiles, and a
comparison chart image. Same palette and type style across all modules.

## QC (open every image yourself)
- The main image background is really white, edge to edge, with no grey cast. If the model
  can't get pure white, say so and suggest flattening the cut-out onto white in an editor.
- No invented claims, text spelled right, the product not altered.
State any rule a result breaks and redo it. A new seed (or none) gives a new take.

## Licences
Listing images are commercial. Check each card's `licence`: some edit recipes (and app presets
built on them) are non-commercial, for example the Qwen-Image 2.1 family.
