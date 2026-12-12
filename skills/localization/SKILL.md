---
name: localization
description: Localise videos, voice-overs, subtitles and copy into other languages - dub a video in the speaker's own voice with optional lip sync, translate subtitles with their timing, or translate ad copy and in-image text. Use for "dub this video", "the same video in Spanish", translated subtitles, or a voice-over in another language.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Translate and Dub

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, outputs, licence, whether this ComfyUI has everything),
`prepare` if something is missing (ask the user before `download: true`), then `run` and
`check`. To pass a result on, `check(job, save_to: <folder>)` and give the saved path as the
next input (stdio server), or a data: URL.

## Dub a video (speech in, speech out)
1. **Separate and transcribe.** `find(does: "separate-audio")`. A dub-prepare recipe returns the
   voice stem, the background stem (music and effects), timed cue lines and the detected
   language in one job. It takes the video itself as audio input.
2. **Translate.** `find(does: "translate")`, the cue lines as the text, with an instruction to
   keep every line's timing and line count and translate into <language>. Or translate them
   yourself. Read the result: every cue present, timings unchanged.
3. **Voice.** `find(does: "tts")`, a cloning recipe that takes a language. The voice stem (a
   clean 5-15 s stretch of it) is the voice reference. One job per language. For tight sync,
   voice cue by cue or paragraph by paragraph.
4. **Lip sync** (skip for voice-over-only footage): `find(does: "lipsync")`, a video-to-video
   recipe that takes the original video and the new voice.
5. **Mix.** `find(does: "mux")`, a recipe that takes the new voice plus a second track: the
   background stem goes there, at about 0 dB (it is the original mix).

There is no one-job dub: show the user the translated lines before voicing when they can review
them.

## Subtitles only
`transcribe` (timed cue lines) → `translate` (timing kept) → either deliver the cues as an .srt
for the user's editor, or burn them in with a `captions` recipe if one takes given text. Some
caption recipes transcribe and burn in one job, in the source language only.

## Speech to translated text
`find(does: "translate")` also lists recipes that take audio and return the translation
directly, useful for a quick read of foreign footage.

## Copy and in-image text
Translate yourself: adapt idioms, keep brand names, keep units and prices unless the user says
to change them. For text inside images, use image-repurposer.

## Quality
- Name the languages up front. One job per language.
- Flag lines that run long after translation (German and French run about 20% longer). The dub
  will rush there: shorten the translation rather than speed up the voice.
- Listen to each dub: names pronounced right, no cut-off endings, the background level natural.
- Suggest a native-speaker review for legal or medical content.

## Licences and consent
Clone only the speaker's voice with their consent. Check each card's `licence` for commercial
work; some caption code and lip-sync weights carry restrictions.
