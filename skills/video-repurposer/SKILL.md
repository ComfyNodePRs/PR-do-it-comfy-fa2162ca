---
name: video-repurposer
description: Turn one existing video into platform-ready cuts - reframe to new aspect ratios for TikTok, Reels, Shorts, YouTube, LinkedIn or X, cut a long video into short moments, burn in captions, translate or dub - and check each result before delivery. Use when the user supplies a video and wants it adapted ("make this vertical", "cut this into shorts", "add captions"); not for new footage.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Video Repurposer

Deliver finished files, one per platform, each checked.

## Targets
| Platform | Ratio | Length |
|---|---|---|
| TikTok, Reels, Shorts | 9:16 | up to 60 s (best 15-30 s) |
| Instagram feed | 4:5 or 1:1 | up to 60 s |
| YouTube | 16:9 | any |
| LinkedIn, X | 1:1 or 16:9 | up to 2 min |

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## Steps
1. **Cut** (a long source, or "highlights"): `transcribe` the video first and read the timed
   cues. Pick the strongest 15-30 s moments: a clear hook in the first 2 s, a complete thought,
   an ending that lands. Propose them by time, then `trim` each.
2. **Reframe.** Two ways:
   - Crop: when the subject stays near the centre, a crop is cleanest. `find(does: "trim")`
     lists a segment-resample recipe that cuts a segment at a set `aspect_ratio`, size and
     frame rate, centre-cropped. Keep the source's frame rate, and put the sound back after.
   - Extend: when a crop would cut the subject, `find(does: "reframe")` fills the new area around
     the full frame with a video model. Only use it when the ratio really changes; it works on
     short segments, so split long clips and join after.
3. **Captions:** `find(does: "captions")` to transcribe and burn in, or hand over the cues as an
   .srt. Big, centred lower third, about 6 words per line, inside the platform's safe area (not
   behind the UI at the bottom and right of 9:16 apps).
4. **Translate or dub** (if asked): the localization skill.
5. **Sound:** check that each cut kept its audio; put it back with `mux` if a step dropped it.

## QC before saying it's done
For every output: the job is done, the ratio is right, the subject is not cut off, the captions
match the speech, and the audio is in sync. If something fails, redo only that step. List the
deliverables with platform, ratio and length.

## Licences
Check each card's `licence` for commercial work; some caption code is non-commercial. Only
repurpose footage the user has the rights to.
