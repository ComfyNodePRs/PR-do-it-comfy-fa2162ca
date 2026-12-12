---
name: character-sheet
description: Cast a character, lock the wardrobe, and make a verified multi-view reference sheet (front, side, back, portrait) to reuse for a recurring character across images and videos. Use for "character sheet", "turnaround", "model sheet", a mascot, or a story that needs the same person in many shots.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Character Sheet

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 1. Casting
- **From a brief.** Write the character in one paragraph: age, build, face (shape, eyes, skin,
  hair), wardrobe (each garment with colour and material), and one signature detail (a scar, a red
  scarf). This paragraph is the character's canon: reuse it word for word in every later prompt.
- If the user wants to choose the face, make 3 portrait candidates first (`t2i`, three runs with
  different seeds) and let them pick.
- **From a photo.** The sheet must keep that face: use `edit` recipes with the photo as input.

## 2. The sheet
- **From text:** `find(does: "character-sheet")`. These recipes draw a turnaround on one image and
  may also return the views as separate tiles (e.g. `soul-cast-sheet-zimage`).
- **From a photo or a chosen portrait:** `find(does: "edit")`, with the prompt below. For single
  extra views, an angle recipe or the `presets(kind: "apps", query: "angle")` presets turn the
  camera around one photo.
- Prompt: "Character reference sheet of <canon paragraph>. Four views on one sheet: full-body
  front, full-body side profile, full-body back, head-and-shoulders portrait. Identical face,
  hairstyle and outfit in every view. Neutral pose, arms slightly away from the body. Plain
  light-grey background, even studio light, no text."
- `aspect_ratio: "16:9"`, `resolution: "2K"` if the card takes it.

## 3. Verify (open the image)
Face, hair, outfit colours and the signature detail must match in every view. Nothing may be cut
off. If not, redo with a stronger "identical in every view" instruction or a new seed. State what
you checked.

## 4. Reuse
- Keep three things together: the sheet file, the portrait, and the canon paragraph.
- In later image jobs, pass the sheet or portrait to an `edit` recipe ("the person from the
  reference image, same face and outfit") and repeat the canon paragraph.
- In video jobs, make each shot's first frame that way, then animate it with `i2v`.
- Note the seed of good results; giving it again reproduces the take.
- For long series, a character LoRA trained elsewhere can be attached to `run` with `loras`
  (files from ComfyUI's loras folder).

## Licences
Check the card's `licence` when the character is for commercial use. Some angle and edit
recipes are non-commercial. Don't build a sheet of a real person without their consent.
