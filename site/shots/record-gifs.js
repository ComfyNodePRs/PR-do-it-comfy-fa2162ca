// node record-gifs.js <outdir> [ids,comma]: records each shot as a GIF.
// Serve the shots page first: npx vite preview shots --config shots/vite.config.ts --port 4440
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const [,, outDir, only=''] = process.argv;
const SLOW = 3, FPS = 12, SECS = Number(process.env.SECS || 13);
(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch();
  const probe = await b.newPage();
  await probe.goto('http://localhost:4440/?s=x', { waitUntil: 'networkidle' });
  const all = await probe.evaluate(() => window.__shots); await probe.close();
  const ids = only ? only.split(',') : all;
  for (const id of ids) {
    const ctx = await b.newContext({ viewport: { width: 500, height: 640 }, deviceScaleFactor: 2, reducedMotion: 'no-preference' });
    const p = await ctx.newPage();
    await p.addInitScript((slow) => { window.__stageshow = { slow } }, SLOW);
    const cdp = await ctx.newCDPSession(p);
    await cdp.send('Animation.enable'); await cdp.send('Animation.setPlaybackRate', { playbackRate: 1 / SLOW });
    const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.goto(`http://localhost:4440/?s=${id}`, { waitUntil: 'networkidle' });
    await p.evaluate(() => document.fonts.ready);
    const frames = path.join(outDir, `.frames-${id}`); fs.rmSync(frames, { recursive: true, force: true }); fs.mkdirSync(frames);
    const el = await p.$('#shot');
    const start = Date.now(), every = 1000 / FPS * SLOW, n = SECS * FPS;
    for (let i = 0; i < n; i++) {
      await p.waitForTimeout(Math.max(0, start + i * every - Date.now()));
      await el.screenshot({ path: path.join(frames, `f${String(i).padStart(4, '0')}.png`) });
    }
    const out = path.join(outDir, `${id}.gif`);
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(frames, 'f%04d.png'),
      '-vf', 'mpdecimate=hi=200:lo=100:frac=0.1,scale=500:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle',
      '-fps_mode', 'vfr', out]);
    fs.copyFileSync(path.join(frames, `f${String(n - 1).padStart(4, '0')}.png`), path.join(outDir, `.last-${id}.png`));
    fs.rmSync(frames, { recursive: true, force: true });
    console.log(id, (fs.statSync(out).size / 1e6).toFixed(2) + ' MB', errs.length ? errs : '');
    await ctx.close();
  }
  await b.close();
})();
