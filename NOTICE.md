# Notices

## Fuobe (MIT)

Most of what this pack knows comes from [Fuobe](https://github.com/workingprototype/Fuobe), an open creative studio on
ComfyUI, under the MIT licence (Copyright (c) 2026 workingprototype and the Fuobe contributors):

- `recipes/*/workflow.json`: Fuobe's ComfyUI graphs (`workflows/comfyui/`), unchanged.
- `recipes/*/recipe.json`: generated from Fuobe's `workflows/comfyui/manifest.json` (bindings, defaults, limits,
  trained sizes, models, node packs, VRAM, licences, GPU test status) by `scripts/import_fuobe.py`.
- `presets/*.json`: generated from Fuobe's preset catalog (`src/lib/catalog/`).
- `comfyui_harness/compose.py`: canvas, frame, binding and LoRA rules ported from `src/lib/comfy.ts`.
- `comfyui_harness/tools.py`: `explain_comfy_error` and output collection follow `src/lib/comfy.ts` and
  `src/server/providers/comfyui.ts`.
- `skills/`: adapted from Fuobe's playbooks (`skills/`).
- `docs/gallery/` and `GALLERY.md`: Fuobe's preview renders (`public/previews/`, `public/examples/` and the showcase
  reels in `docs/media/gifs/`), resized to WebP and the clips cut to short loops by `scripts/build_gallery.py`. Fuobe
  says every preview was rendered locally on ComfyUI, with the open models its cards list.

## Stageshow (MIT)

`docs/duet/`, `docs/connect/` and the GIFs in `docs/stages/` are built with the React kit from [Stageshow](https://github.com/benjitaylor/skills) (MIT, Copyright (c)
2026 Benji Taylor; the licence ships as `docs/duet/LICENSE-stageshow.txt`). Its product photos and clips are Fuobe renders, as above. Claude and Claude Duet are Anthropic's, Grok Bot is xAI's
and Muse is Meta's. Their screens are drawn plainly, without logos, from public docs; the pages are not made or
endorsed by any of them.

## Sloosh clay critters

The clay animals on the site, in the banner and in this README (`docs/critters/`, `assets/critters/`) are from the
[Sloosh design system](https://sloosh-design-system.tech-9ce.workers.dev/critters), used unchanged and placed by its
rules: bare on yellow or light paper, in a yellow disc on dark, one at a time. They are not covered by this repo's
MIT licence.

## Workflow sources

Each card's `source` names where its graph started (ComfyUI's templates, a model vendor's example, a node pack's
example, or Fuobe). Those graphs keep their authors' terms.

## Models

The harness downloads nothing on its own. When asked, `prepare` fetches the files a card lists from their own links.
Every model has its own licence, shown on its card as `licence`. Some limit commercial use; the MiniMax H3 Community
License excludes the US, EU, UK and South Korea. Check before you ship work.

## ComfyUI

ComfyUI is made by Comfy Org and its contributors. This pack is an independent project, not made or endorsed by Comfy Org.
