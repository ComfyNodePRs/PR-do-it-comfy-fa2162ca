---
name: faceless-video
description: Produce a finished narrated, illustrated video - explainer, channel episode, history or documentary piece, story, or kids video - with a narrator over stylised scenes, music and captions. Use for "a faceless video", a YouTube/TikTok episode with narration over visuals, or a narrated story; not for script-only requests (youtube-script) or an on-screen presenter (narration).
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Faceless Video

A faceless video is a script read by a narrator over a sequence of scenes in one visual style.

## 1. Brief (ask at most one question)
Topic, length (default 60 s), format (9:16 for Shorts, TikTok and Reels; 16:9 for YouTube),
style, narrator voice (calm, energetic, warm), audience (adults or kids).

Style ideas, written as words in every scene prompt: editorial motion graphics (cut-outs, labels,
diagrams), stickman cartoon, watercolour chronicle, fairy-tale storybook, paper diorama, pastel
flat 2D, toy-like 3D, hand-drawn sketch, poster vector, paper collage, whiteboard doodle, low
poly, pixel art, claymation, isometric flat vector.

## 2. Script and scenes
- Write the narration first, about 150 words per minute.
- Split it into scenes of 5-10 s: each scene is its lines plus one visual description in the
  chosen style.
- Write a style line (medium, palette, light, texture) and paste it unchanged into every scene
  prompt. Describe any recurring character or mascot the same way every time.
- Show the scene list before generating.

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 3. Produce
1. **Narration.** `find(does: "tts")`, the whole script in one job (the TTS node splits long text
   itself). Local TTS clones a voice from a clean 5-15 s reference recording.
2. **Timing.** Run `find(does: "transcribe")` on the narration. Its timed cue lines tell you
   where each scene's lines start and end; set each scene's length from them.
3. **Stills.** One `t2i` run per scene, the scene prompt plus the style line, `aspect_ratio` set.
   Keep one seed across scenes for a steadier look. For a recurring character, make one good
   still and derive the others with `edit` ("the same character from the image, now ...").
4. **Motion.** Per still, either:
   - `find(does: "i2v")`, `duration` = the scene length (up to about 5 s per clip), a slow
     push-in or pan, gentle motion in the scene. `presets(kind: "motions")` has tuned camera
     moves (run with `preset: <id>`); or
   - cheaper, "frame by frame": `find(does: "still-motion")` for a Ken Burns pan and zoom over
     the still, no model needed.
5. **Join.** `find(does: "concat")`. Each recipe joins 2-4 clips; for more, join in groups, then
   join the groups. Plain joins need clips at one frame rate.
6. **Music.** `find(does: "music")`, "instrumental, no vocals", the mood, and `duration` = the
   video's length.
7. **Mix.** `find(does: "mux")` with a recipe that takes the narration plus a second track for the
   music bed, about -12 dB under the voice.
8. **Captions.** `find(does: "captions")` to burn them in, or deliver the cue lines from step 2
   as an .srt for the user's editor. Big, centred lower third, about 6 words per line.

## 4. Check and finish
- Open a few stills before animating: one style, the character consistent, no stray text.
- Watch the final file: the scene changes land on the narration, nothing cut off at the end.
- Offer to redo any one scene alone, a thumbnail (thumbnail-generation), and for a series, keep
  the style line, voice reference and seed so the next episode matches.

## Licences
For a monetised channel, check each card's `licence`. Some caption and music recipes are
non-commercial.
