---
name: video-remix
description: Remix a reference edit for the user's subject - recreate a short video's cuts, camera motion and soundtrack with the user's own person or product - or restyle and cut the user's own footage to a brief. Use when the user gives a reference video plus subject photos and says "make this edit with me" or "do this trend with my product", or "edit my footage like this".
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Video Remix

Keep the reference's timing, camera motion and soundtrack. Put the user's subject in it.

## Inputs
- A reference video, 1-30 s.
- 1-5 photos of the subject (person or product): clear, well lit, the whole subject visible.
- With a reference and photos, no written brief is needed.

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 1. Find the cuts
Ask the user for the cut times, or read them yourself: a `write` recipe that reads video (e.g.
`reference-brief-gemma4`) can list the shots, pacing and music when you instruct it to. A short
single-shot reference is one segment.

## 2. Per segment
1. Cut it out: `find(does: "trim")` with the segment's start and length. Keep segments at about
   5 s or less; split longer shots.
2. Its first frame: `find(does: "frame")` at the segment's start.
3. Swap the subject into that frame: `find(does: "edit")`, an edit recipe whose card takes a
   second image. "Replace the person in the first image with the person from the second image;
   keep the pose, framing, light and background exactly."
4. Regenerate the segment with the reference's motion. Two routes, by what moves:
   - Camera and scene motion: `find(does: "v2v")`, a restyle recipe that takes the segment plus
     the new first frame and follows its depth and motion.
   - A person's body motion (dance, gestures): `find(does: "motion-transfer")`, which drives the
     new subject image with the segment's movement.
5. Check the segment before moving on.

## 3. Assemble
- Join in order: `find(does: "concat")` (2-4 clips per run; join in groups for more). Plain
  joins need one frame rate; some concat recipes resample, the card says so.
- Put the reference's soundtrack back: `find(does: "mux")`, a replace recipe, with the reference
  video's audio. The picture length must match the original cut times.

## Whole-video swaps
To swap one character through a whole clip in one pass, also try
`find(does: "video-character-swap")` or `find(does: "video-swap")`. Read the licence first.

## Own footage
Restyle with `v2v` (segment by segment, as above), cut with `trim`, join with `concat`, add
captions with `captions`. See video-montage for the assembly details.

## Tell the user up front
Each segment is regenerated, so faces and products can drift slightly between cuts. Offer to
redo a weak segment alone with a new seed.

## Licences
Check each card's `licence`. MiniMax H3 recipes (several swap recipes are built on it) are not
licensed in the US, the EU, the UK or South Korea. Only remix footage the user has the right to
use, and don't put a real person into a video without their consent.
