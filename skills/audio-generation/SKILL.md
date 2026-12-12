---
name: audio-generation
description: Make audio with local open models - voice-overs, dialogue between voices, music tracks and beds, sound effects, sound for a silent video, voice changing and cloning, stem splitting and voice clean-up - and write prompts each kind of model understands. Use for "a jingle", "background music", "a whoosh sound", "add sound to this video", "make this sound like me" or "a conversation between two characters".
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# Audio Generation

## Pick the job
| Want | `does` |
|---|---|
| Speech from text | `tts` |
| Two speakers | `dialogue` |
| Music, songs, beds | `music` |
| One sound effect | `sfx` |
| Sound for a silent video | `v2a` |
| Change a voice into another | `voice-change` |
| Split voice from music and effects | `separate-audio` |
| Remove noise and room echo | `enhance-voice` |
| Loop a track to a length | `audio-loop` |

## Harness flow
`find(does: "<job>", max_vram_gb: <the GPU's VRAM, which find reports>)`, then `describe` the
pick: its input names (some music recipes take style tags and lyrics, some TTS recipes need a
voice reference), its licence, and whether this ComfyUI has everything. `prepare` if something is
missing (ask the user before `download: true`), then `run` and `check`. Media inputs take a data:
URL, a file in ComfyUI's input folder, or a local path (stdio server).

## Prompting each kind
- **Speech.** The exact words only. Emotion comes from punctuation and short sentences. Spell
  out numbers and symbols as spoken ("$4.99" → "four ninety-nine"). Local TTS recipes clone a
  voice from a reference recording, not a voice id: give a clean 5-15 s clip with no music.
  Set the language when the card has a language input.
- **Music.** Genre, tempo in BPM, mood, instruments, structure, length, and "instrumental" when
  there are no vocals: "lo-fi hip hop, 80 bpm, warm Rhodes, vinyl crackle, mellow, instrumental".
  For songs, put lyrics with [Verse] / [Chorus] markers in the lyrics input when the card has one.
  Set `duration` in seconds.
- **SFX.** One sound, physical words, and its length: "heavy wooden door slowly creaking open,
  then a dull thud, 3 seconds, dry room".
- **Video to audio.** The video in the video input. Describe what should be heard, not what is
  seen: "footsteps on gravel, distant birds, light wind".

## Delivery
- Offer 2 takes for music. Leave the seed out for a new take; give it again to repeat one.
- To put audio on a video: `find(does: "mux")`. One recipe replaces the soundtrack; another mixes
  a voice with a second track (a music bed or the original background) at a set volume, about
  -12 dB under speech. A soundtrack longer than the video is cut at the video's end.
- Listen before handing over: clipped endings, pronunciation of names, unwanted vocals in an
  "instrumental" track.

## Licences
Check the card's `licence` for commercial work. Several audio models are non-commercial or
limited: some music and SFX weights are CC-BY-NC, Stability's community licence has a revenue
cap, and Tencent Hunyuan models (e.g. Hunyuan Foley) exclude the EU, the UK and South Korea.
Only clone a voice the user owns or has permission to use.
