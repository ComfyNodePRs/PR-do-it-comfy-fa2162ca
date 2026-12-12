# The stage shows `( ◕‿◕ )`

Source for the animated pages and GIFs, built with the [Stageshow](https://github.com/benjitaylor/skills) React kit
(MIT, by Benji Taylor). The kit isn't vendored here.

| Folder | Builds | What it is |
|---|---|---|
| `duet/` | `docs/duet/` | Eight scenes of the harness inside Claude Duet |
| `connect/` | `docs/connect/` | Setting it up in Claude, Duet, Grok Bot and Muse, plus the configurator |
| `shots/` | `docs/stages/*.gif` | One scene per page, for recording GIFs (`?s=<id>`) |

```text
  stageshow/            ← a clone of benjitaylor/skills, then `npm install`
  ├── kit/
  ├── duet/     ← site/duet     (+ public/img from docs/duet/img)
  ├── connect/  ← site/connect  (no pictures of its own)
  └── shots/    ← site/shots
```

## Build

```bash
git clone --depth 1 https://github.com/benjitaylor/skills.git /tmp/skills
cd /tmp/skills/stageshow && npm install
cp -r /path/to/do-it-comfy/site/{duet,connect,shots} .
mkdir -p duet/public && cp -r /path/to/do-it-comfy/docs/duet/img duet/public/img
```

```bash
OUT=/path/to/do-it-comfy/docs/duet npx vite build duet --config duet/vite.config.ts --emptyOutDir
OUT=/path/to/do-it-comfy/docs/connect npx vite build connect --config connect/vite.config.ts --emptyOutDir
```

`--emptyOutDir` clears the folder, so copy `poster.webp` and `LICENSE-stageshow.txt` back afterwards. The connect
build also copies `duet/public/img` into `docs/connect/img`, but the connect page uses none of it, so it's gitignored.

The built pages stay committed: the build needs a clone of the kit and an `npm install` that this repo doesn't pin,
so CI can't rebuild them the same way every time. Counts quoted in the scenes are kept in sync by
`scripts/sync.py`, in both `site/` and the built bundles.

## GIFs

```bash
npx vite build shots --config shots/vite.config.ts
npx vite preview shots --config shots/vite.config.ts --port 4440 &
node shots/record-gifs.js /path/to/do-it-comfy/docs/stages
```

Needs Playwright with Chromium, and ffmpeg. Each stage plays three times slower while 2× frames are taken twelve
times a second of stage time; ffmpeg drops repeated frames and builds one palette per GIF.

The pictures are Fuobe renders from `docs/gallery/`. Grok Bot, Muse and Claude screens are drawn plainly, without
their logos; menus follow each product's public docs as of December 2026.
