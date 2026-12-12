---
name: narration
description: Speech narration in two modes, picked by the input - text plus a voice reference becomes finished narration takes in one consistent voice; a photo plus narration becomes a talking on-screen presenter clip. Use for a voice-over, a narrated read of a script, audiobook-style reading, or a talking presenter; not for music, sound effects or singing (audio-generation).
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Narration

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## Mode A: text + voice → narration takes
1. **Script.** Use the user's text verbatim. If they gave a topic, write the script first and
   show it. Fix only obvious typos. Spell out numbers, symbols and abbreviations the way they
   should be spoken ("$4.99" → "four ninety-nine", "Dr." → "Doctor").
2. **Length.** For a fixed length (a 30-second spot), estimate about 150 words per minute at a
   normal pace and trim or extend the script before generating. Say the estimate.
3. **Voice.** `find(does: "tts")`. Local TTS clones a voice from a reference recording: a clean
   5-15 s clip, one speaker, no music, in the energy you want. Ask the user for one, or for
   permission to use an existing one. Set the language if the card takes one. Expressiveness and
   pacing controls, when the card has them, change the read more than the words do.
4. **Blocks.** The TTS node splits long text itself, so one job gives one continuous file. Split
   into 20-40 s blocks (at paragraph breaks) only when takes must be redone one by one: same
   recipe, same reference, same settings and seed for every block. Deliver blocks as numbered
   files in order.
5. Offer 2 takes of the opening line when the tone matters (leave the seed out for a new take).

## Mode B: photo + narration → on-screen presenter
1. Voice the narration as in Mode A, or use the user's recording.
2. Make the presenter talk: `find(does: "lipsync")` and pick a recipe that takes one image plus
   audio (e.g. `infinitetalk-native`). The photo: a clear, front-facing face, shoulders visible,
   good light. The `presets(kind: "apps", query: "talking")` preset is a tuned start.
3. The prompt can steer the presenter: "speaks warmly to camera, small natural head movements,
   occasional hand gestures".
4. To change the words in existing footage of a person instead, pick a lipsync recipe that takes
   a video plus the new audio.
5. Tell the user the presenter clip is ready to place over or beside their video in an editor.
   To join it end to end with other clips, use video-montage.

## Checks (listen, then tell the user what to listen for)
Pronunciation of names, pacing at commas, the last word not cut off, no artefacts at block
edges. For Mode B, watch the mouth on plosives (p, b, m) and the first second. Offer a slower or
more energetic take.

## Licences and consent
Clone a voice or animate a face only with that person's permission. For commercial work check
each card's `licence`; some lip-sync weights carry use-based restrictions.
