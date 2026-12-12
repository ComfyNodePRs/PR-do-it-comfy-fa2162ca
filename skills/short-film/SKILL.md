---
name: short-film
description: Direct a photoreal multi-clip short film or scripted scene - logline, shot list, consistent characters across shots, one clip per shot, then the clips joined with score and sound. Use when the result is two or more clips, several scenes, or a video over about 10 seconds with recurring characters, including "stitch them into one" briefs; not for creator formats (ugc-video) or motion graphics (motion-design).
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Short Film

Think like a director: story first, then coverage, then the look. Keep characters and wardrobe
identical in every shot.

## 1. Development (in the chat, before any generation)
- A logline in one sentence. Ask at most one question if the genre or ending is unclear.
- A shot list of 3-8 shots. For each: shot size (wide, medium, close-up, insert), the action,
  the camera move (push-in, dolly, crane, handheld, static), any spoken line, and the length.
- The look: era, palette (2-3 colours), light (golden hour, neon night, overcast), lens
  (anamorphic 40mm, 85mm portrait), grain. Write it as one look line reused in every prompt.
Show the shot list compactly, then go.

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 2. Consistency
- Each character needs a reference: a character sheet (character-sheet skill) or one hero still.
- Make the first frame of every shot as a still that reuses the reference: `edit` with the
  reference as input ("the woman from the reference image, same face, hair and coat, now ...").
  Pick an edit recipe whose card takes a second image when two characters share a shot.
- Repeat the character's description and the look line in every prompt.
- Open each still before animating: faces, wardrobe and light consistent across shots.

## 3. Shots
- One `i2v` run per shot from its still. Prompt: action in time order, then camera, then light:
  "She turns from the window as the rain starts; slow push-in from medium to close-up; cold blue
  moonlight, warm practical lamp."
- `duration` per the shot list (about 5 s per clip on most recipes). `presets(kind: "motions")`
  gives tuned camera moves.
- Match cuts and transitions: `flf2v` between the last frame of one shot and the first of the
  next (`frame` extracts a clip's last frame).
- Some video recipes take a shot-list prompt and cut inside one clip; their card notes say so.
- Draft at 480p, render keepers at 720p with the same seed.
- Load cinematic-video-prompter for prompt structure.

## 4. Assembly and sound
1. Join in order: `find(does: "concat")` (2-4 clips per run; join in groups for more). Plain
   joins need one frame rate across clips; some concat recipes resample, the card says so.
2. Score: `find(does: "music")`, the mood, tempo and "instrumental", `duration` = the film.
3. Effects and ambience: `v2a` on the joined film describes what should be heard.
4. Mix: `find(does: "mux")`, a recipe that takes two tracks (effects plus the score as the bed).
5. Dialogue: voice each line (`tts`) and lip-sync the shot (`lipsync`, a video-plus-audio
   recipe) before joining. Recipes whose title says "+ Audio" make their own sound.
6. Optional polish: `interpolate` for smoother motion, `upscale-video` for the final.

## 5. Review
Watch the joined film. Name the weakest shot and offer to redo it alone (new seed, simpler
action, or a better still).

## Licences
Check each card's `licence` for commercial work. MiniMax H3 recipes are not licensed in the US,
the EU, the UK or South Korea.
