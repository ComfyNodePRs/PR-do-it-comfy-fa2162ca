---
name: marketing-cards
description: Make posters, Meta and Instagram ad creatives and promo cards built around the user's own product photo, with a designed layout, a headline, short copy and a call to action, plus optional animated versions. Use for "make a poster", "an Instagram ad", "a sale banner" or "a promo card" when the user has a product photo; for plain product photos use product-photoshoot.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Marketing Cards

## 1. Copy first
From the brief, write:
- a headline of 2-6 words (a benefit or an offer: "Sleep like it's Sunday", "30% off this week"),
- one supporting line (12 words or fewer),
- a CTA of 1-3 words ("Shop now", "Try it free").
Keep brand and product names exact. Don't invent prices, dates or claims.

## 2. Layout families (one per card, vary across a set)
| Layout | Good for |
|---|---|
| Hero centre: product big in the middle, headline above, CTA below | launches |
| Split: product one side, copy the other | feature callouts |
| Offer burst: a big % or price badge | sales |
| Lifestyle + overlay: product in a scene, copy on a band | social feed |
| Listing card: white background, 3 benefit icons with labels | marketplaces |
| Testimonial: a short quote with stars | trust |

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 3. Generate
- One `run` per card, with an `edit` recipe and the product photo as input, so the product stays
  exact. A product-shot edit recipe helps with the scene and light.
- Prompt: "Keep the product exactly as in the photo: same shape, colours, label." Then the
  layout in words (where the product sits, where the copy goes), then every text element quoted
  exactly, then "no other text".
- `presets(kind: "apps", query: "product")` lists tuned product and ad presets (`run` with `preset: <id>`); read the
  preset's recipe licence first.
- Ratios: 4:5 feed, 9:16 Stories, 1:1 marketplaces, 16:9 banners. "The full set" means 4:5, 9:16
  and 1:1.

## When the words come out wrong
Local edit models draw short headlines well and long copy poorly. Two fallbacks:
- Render the card without words, asking for clean empty space where the copy goes, and hand the
  user the copy to set in their own brand fonts.
- For a text-led poster with the product only described, use layout-poster.

## 4. QC (open every card)
Spelling letter by letter, the CTA present, the product undistorted, text not over the product.
Redo failures with a new seed. Name each file by layout and ratio.

## 5. Animated versions (optional)
`find(does: "i2v")` from the finished card, `duration: 5`, subtle motion only (a light sweep, a
slow push-in, floating particles). Text may wobble in motion: animate the wordless version and
add the copy in an editor if it does. The "Product" app presets (`presets(kind: "apps")`) offer
tuned product clips such as turntables and billboards.

## Licences
Ads are commercial. Check each card's `licence`. Many app presets run on the Qwen-Image 2.1 edit
family, which is non-commercial; the Qwen-Image-Edit 2509 and 2511 weights are Apache-2.0.
When a card's licence is empty, look up the model before commercial use.
