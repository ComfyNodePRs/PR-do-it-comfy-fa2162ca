---
name: product-photoshoot
description: Studio product photos without a studio - packshots on clean backgrounds, brand-colour backdrops, lifestyle scenes, macro details, turntable clips and 3D models, from the user's own product photo. Use for product photos, packshots, e-commerce or catalog images, or "make my product look premium"; not for ads with headlines (marketing-cards) or full marketplace sets (amazon-listing-images).
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Product Photoshoot

Turn one product photo into a set of studio-quality images. The product stays exactly the same
(shape, colours, label text, logo). Only the scene changes.

## 1. Get the product
- Use the photo the user attached. If there is none, ask for one clear photo: front-facing, even
  light, no hands.
- For pure packshots from a busy photo, cut it out first: `find(does: "bg-remove")`.

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 2. Plan the set
Unless the user says otherwise, 4 shots, one `run` each:
1. **Hero packshot:** seamless white or light-grey sweep, soft shadow under the product, 1:1.
2. **Brand-colour backdrop:** a solid or gradient backdrop in a colour that suits the product,
   hard light and a defined shadow, 4:5.
3. **Lifestyle:** the product in use in a believable setting (kitchen counter, bathroom shelf,
   desk, outdoors), shallow depth of field, 4:5.
4. **Detail or macro:** a close-up of the texture, cap, nozzle or label, 1:1.
Ask one short question only if the use is unclear (web shop, social or print).

## 3. Recipes
- `find(does: "edit")` with the product photo as input. A product-shot recipe that relights a
  product into a new scene is a good default (e.g. `product-shot-qwen-edit-2509`).
- `presets(kind: "apps", query: "product")` has tuned presets: packshot, product placement,
  product in a scene. Read the preset's recipe licence before commercial use.
- Edit recipes without an `aspect_ratio` input keep the source's shape. For other ratios, extend
  the canvas with an `outpaint` recipe afterwards (see image-repurposer).

## 4. Prompting
Write each prompt in this order:
- what stays: "Keep the product exactly as in the photo: same shape, colours, label and logo,
  undistorted",
- the set: surface, backdrop, props, palette,
- the light: key, fill, rim, softness, direction,
- the camera: lens, angle, depth of field ("100mm macro, eye level, f/4"),
- the finish: "commercial product photography, high detail, no extra text".
Never invent text on the product. Add no hands or people unless asked.

## 5. Check and next steps
Open every result. If a label is garbled or the shape drifted, redo that shot with a stronger
"keep the label exactly" instruction and a new seed. Then offer:
- an upscale of the favourite (`upscale-image`),
- a 5 s turntable or orbit clip (`i2v` with an orbit move from `presets(kind: "motions",
  query: "orbit")`, or the product-360 app preset),
- a 3D model (`image-to-3d`) from the clean cut-out,
- ad versions (marketing-cards) or a listing set (amazon-listing-images).

## Licences
Product photos are usually commercial. Check each card's `licence`: many product app presets run
on the Qwen-Image 2.1 edit family, which is non-commercial; the Qwen-Image-Edit 2509 and 2511
weights are Apache-2.0. Some 3D recipes exclude the EU, the UK and South Korea.
