---
name: ugc-video
description: Make finished UGC-style videos in six creator formats - creator review, product-only voice-over, unboxing, wearable try-on, step-by-step tutorial and app or website tour - from a product photo and optionally a creator photo. Use for a UGC video, a creator-style review, a TikTok or Reels ad with a person talking about the product, an unboxing or a try-on; not for scripts alone (youtube-script) or cinematic commercials (short-film).
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# UGC Video

UGC works because it looks real: a phone camera, natural light, a person talking to camera,
quick cuts. Pick **one** format from the brief:

| Format | When | Shape |
|---|---|---|
| Creator review | "review", "testimonial", "talking about" | the creator holds the product, talks to camera |
| Product-only voice-over | no person wanted | close product shots + voice-over |
| Unboxing | "unboxing", a new arrival | hands open the box, the reveal |
| Try-on | clothing, shoes, jewellery, glasses | the creator wears it, mirror or full body |
| Tutorial | "how to", steps | 3-5 short steps with the product |
| App or website tour | an app or a site | screen-style shots + the creator's reaction |

A product link alone doesn't mean "website tour".

## Harness flow
Every step is one recipe: `find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`,
then `describe` the pick (inputs, licence, whether this ComfyUI has everything), `prepare` if
something is missing (ask the user before `download: true`), then `run` and `check`. To pass a
result on, `check(job, save_to: <folder>)` and give the saved path as the next input (stdio
server), or a data: URL.

## 1. Inputs
- The product photo.
- A creator photo if the user has one. Without one, make one with `t2i`: "a relatable
  25-year-old creator, natural makeup, casual hoodie, bedroom with soft window light, phone
  selfie framing, 9:16".
- A voice reference: a clean 5-15 s recording for the TTS to clone (the user's, or one they have
  rights to).

## 2. Script (always first)
15-30 s: a hook in the first 2 seconds ("I didn't expect this to work..."), 2-3 concrete
benefits, a call to action. Short, spoken sentences, about 150 words per minute. Show the script
and the plan in one message.

## 3. Production (creator review, try-on, tutorial)
1. **Key frame.** `edit` with the creator photo and the product photo, using an edit recipe whose
   card takes a second image: "the creator from the first image holds the product from the second
   image at chest height, smartphone selfie framing, natural window light, 9:16". For try-on,
   the virtual try-on app preset (`presets(kind: "apps", query: "try")`) is a tuned start.
2. **Voice.** `find(does: "tts")`, the script, the voice reference.
3. **Talking video.** `find(does: "lipsync")`, a recipe that takes one image plus audio (e.g.
   `infinitetalk-native`), with the key frame and the voice. Prompt: "talks excitedly to the
   phone camera, natural head movement, slight handheld sway".
4. **B-roll (optional).** 1-2 `i2v` product clips (3-5 s, handheld push-ins). Join them after the
   talking clip with a `concat` recipe that keeps clip 1's sound.

## Product-only voice-over and unboxing
2-3 `i2v` product clips (5 s each, handheld push-ins, hands in frame for unboxing; the unboxing
app preset helps), joined with `concat`, then the voice put on with `mux`.

## 4. Finish
- Watch the result: the product undistorted, the mouth in sync, no frozen first second.
- Offer captions (`captions`, or the cue lines from `transcribe` as an .srt), a second hook
  variant (ad-multiplier), or a 1:1 cut (video-repurposer). Say which take is strongest.

## Licences and honesty
Ads are commercial: check each card's `licence`. Many app presets run on non-commercial models
(the Qwen-Image 2.1 edit family). A generated creator is not a real customer: don't present the
video as a genuine testimonial, and follow the ad platform's rules for AI-generated people.
