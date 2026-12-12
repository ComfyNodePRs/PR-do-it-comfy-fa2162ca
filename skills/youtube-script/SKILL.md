---
name: youtube-script
description: Write a complete YouTube script with a full spoken body in one of six genres - business and finance, tech review, commentary or video essay, storytelling or documentary, true crime, explainer and education - plus hook options, timestamps, production cues, a retention map, and a hand-off to narrate or produce it locally. Use for "write the script for my video", a video script, or an outline with hooks.
compatibility: Needs Harness for ComfyUI (MCP server comfyui-harness) and a ComfyUI with a GPU.
---

# YouTube Script

The script is text you write yourself in the reply. The harness comes in after, to voice and
produce it.

## Genre playbooks
| Genre | Hook style | Structure |
|---|---|---|
| Business / finance | a surprising number or a costly mistake | problem → 3 lessons → takeaway |
| Tech review | the verdict up front, then "but..." | verdict → design → performance → who it's for |
| Commentary / video essay | a provocative claim | claim → evidence → counterpoint → conclusion |
| Storytelling / documentary | drop into the most dramatic moment | cold open → background → escalation → resolution |
| True crime | the unanswered question | the case → timeline → theories → what we know |
| Explainer / education | "by the end you'll know..." | why it matters → 3-5 steps → recap |

Ask at most one question (the genre or the audience) when the topic leaves it open.

## Deliverable (one message, in this order)
1. **Three hook options** (the first 15 seconds, spoken), labelled by angle.
2. **The script:** full spoken text, not bullet points. A timestamp at every section `[00:00]`,
   production cues in brackets: `[B-roll: server racks]`, `[On-screen text: 72%]`, `[Cut to ...]`.
   About 150 spoken words per minute; hit the requested length (default 8 minutes).
3. **Retention map:** where attention dips, and the pattern interrupt planned there (a question,
   a visual change, a story beat) every 60-90 seconds, plus the open loop that carries to the end.
4. **Title and thumbnail ideas:** 3 titles under 60 characters, 2 thumbnail concepts.

## Writing rules
- Write for the ear: short sentences, one idea each, numbers spelled the way they're said.
- Facts, figures and quotes: only what you can stand behind; mark anything the creator must
  verify with `[check]`.
- True crime and commentary: name real people carefully, stick to the public record, and keep
  allegations as allegations.

## Hand-off to the harness
Offer the next step:
- **Voice-over:** the narration skill (`tts` with the creator's voice reference). Strip the
  bracketed cues before voicing.
- **A full faceless episode:** the faceless-video skill. The `[B-roll: ...]` cues become the scene
  descriptions.
- **Thumbnail:** thumbnail-generation, from the thumbnail concepts.
- **Translated versions:** localization.
