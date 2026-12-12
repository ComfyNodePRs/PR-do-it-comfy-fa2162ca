# The Duet page

Source for `docs/duet/`: eight scroll-snapped scenes of the harness inside Claude Duet, built with the
[Stageshow](https://github.com/benjitaylor/skills) React kit (MIT, by Benji Taylor). The kit is not vendored here.

To rebuild:

```bash
git clone --depth 1 https://github.com/benjitaylor/skills.git /tmp/skills
cd /tmp/skills/stageshow && npm install
cp -r /path/to/comfyui-harness/site/duet ./duet
mkdir -p duet/public && cp -r /path/to/comfyui-harness/docs/duet/img duet/public/img
OUT=/path/to/comfyui-harness/docs/duet npx vite build duet --config duet/vite.config.ts --emptyOutDir
```

`--emptyOutDir` clears `docs/duet/`, so copy `poster.webp` and `LICENSE-stageshow.txt` back afterwards (or keep them
in `duet/public/`).

The pictures in `img/` are Fuobe renders from `docs/gallery/`.
