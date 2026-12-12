---
name: video-montage
description: Assemble and finish existing video files - trim, join clips into one file, lay music or a voice under them, burn in captions, smooth or upscale, and export - returning one finished render. Use for "stitch these", "make a montage", "put music on this", "burn in subtitles", and as the final step other skills hand off to.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Video Montage

## 1. Collect the clips
Use the user's files in the order given. Confirm the order in one line if it isn't obvious ("I'll
join them in the order you sent: beach, sunset, fire").

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL. Most steps here need no model and run on the CPU.

## 2. Steps (each feeds the next)
1. **Trim** if asked: `find(does: "trim")` with the start time and length.
2. **Join:** `find(does: "concat")`.
   - Each recipe joins 2-4 clips. For more, join in groups, then join the groups.
   - Plain joins drop sound and expect clips at one frame rate; mixed frame rates play at the
     wrong speed.
   - Some concat recipes resample every clip to one frame rate and keep one clip's sound (the
     card says which). Use them for a voiced clip plus silent b-roll.
   - The joined video takes one size: set `aspect_ratio` and `resolution`; clips of another
     shape are scaled and centre-cropped.
3. **Music:** `find(does: "music")`: genre, tempo, mood, "instrumental, no vocals", and
   `duration` = the montage length. Or use the user's track. `audio-loop` stretches a short
   track to length.
4. **Put the sound on:** `find(does: "mux")`. One recipe replaces the soundtrack. Another mixes a
   main track (a voice) with a second one (music or the clips' original sound) at a set volume,
   about -12 dB for a bed under speech. A soundtrack longer than the video is cut at its end.
5. **Captions:** `find(does: "captions")` to transcribe and burn in, or `transcribe` and hand over
   the cue lines as an .srt.
6. **Polish (optional):** `interpolate` for smoother motion, `upscale-video` for a larger final,
   `export-video` for a delivery codec. Long clips: prefer the chunked recipe variants.

## 3. Deliver
`check` until the last step finishes. Watch the result: no black frames at the joins, sound in
sync, the end not cut early. Reply with the length and what was applied. Offer a vertical cut
(video-repurposer) or a different track.

## Licences
Check each card's `licence` for commercial work. Some caption code is non-commercial. Only use
music the user has the rights to.
