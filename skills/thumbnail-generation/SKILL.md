---
name: thumbnail-generation
description: Make cinematic, click-worthy YouTube and Instagram thumbnails and video covers, from concept to a final high-resolution frame with short bold text, optionally with the user's own face. Use for a thumbnail, a video cover, a YouTube cover or a Reels or Shorts cover.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Thumbnail Generator

A thumbnail has one job: make someone stop scrolling. One subject, one emotion, one idea, at
most 4 words of text.

## 1. Concept (decide before generating)
- Ask for the video's title or topic if it isn't given. If the user has a photo of themselves,
  their face goes in the thumbnail.
- Write 3 distinct concepts, one line each: the subject, the emotion, the visual hook (contrast,
  before/after, a huge object, a question), and the 2-4 word text. Render all three unless the
  user wants one.

## 2. Composition rules
- 16:9 for YouTube (1280x720 minimum), 9:16 for Reels and Shorts covers, 4:5 for the
  Instagram feed.
- Subject on the left or right third, face large (40-60% of the height), eyes toward the text or
  the hook. Text on the opposite side, big, 1-2 lines, high contrast with a stroke or shadow.
- Strong separation: rim light, a darker or blurred background, one saturated accent colour.
- Nothing important in the bottom-right corner (YouTube puts the duration there).

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 3. Recipes
- Without a face: `find(does: "t2i")`, a recipe known for text rendering (the card title or
  notes say so). `aspect_ratio: "16:9"`, `resolution: "2K"` when the card takes it.
- With the user's face: `find(does: "edit")` with their photo as input: "use the person from
  the photo, same face, now <expression> ..." Expression and headshot app presets
  (`presets(kind: "apps", query: "expression")`) help with the face.
- Put the exact headline in quotes and say "the only text in the image".
- An existing video frame as the base: `frame` at the best moment, then `edit` it (the
  "hook frame" app preset turns an opening frame into a stronger hook).

## 4. Finish
- Open every take: reject misspelled text, a cut-off face, or clutter, and redo it with a new
  seed.
- If text keeps failing, render the image with empty space for the words and give the user the
  headline to set in an editor.
- Offer an upscale of the winner (`upscale-image`) and an A/B pair with a different headline.

## Licences
A monetised channel is commercial use. Check the card's `licence`: some text-strong models and
many app presets (Qwen-Image 2.1 edit family) are non-commercial. Use a real person's face only
with their consent.
