// Expected sizes and frame counts from Fuobe's TypeScript, for tests/test_compose.py.
// Replace FUOBE with your checkout, then:
//   npx esbuild scripts/parity_fixtures.ts --bundle --platform=node --tsconfig=FUOBE/tsconfig.json --outfile=/tmp/p.cjs
//   node /tmp/p.cjs tests/fixtures/parity.json FUOBE/workflows/comfyui/manifest.json
import { workflowCanvas, computeFrames, computeDimensions } from "FUOBE/src/lib/comfy";
import { readFileSync, writeFileSync } from "fs";
const m = JSON.parse(readFileSync(process.argv[3], "utf8"));
const ars = [undefined, "16:9", "9:16", "1:1", "4:3", "3:4", "21:9", "2:3", "1365:768"];
const res = [undefined, "480p", "720p", "1080p", "1K", "2K", "540p", "1.5K"];
const canvas: any[] = [];
for (const w of m.workflows) {
  if (!w.bindings.width || !w.bindings.height) continue;
  for (const a of ars) for (const r of res) canvas.push({ id: w.id, aspect_ratio: a ?? null, resolution: r ?? null, expect: workflowCanvas(w, a, r) });
}
const frames: any[] = [];
for (const d of [1, 2, 2.5, 3, 4.2, 5, 7, 10, 15]) for (const fps of [16, 24, 25, 30]) for (const step of [4, 8]) for (const max of [0, 81, 121, 257])
  frames.push({ duration: d, fps, step, max: max || null, expect: computeFrames(d, fps, step, max || undefined) });
const dims: any[] = [];
for (const a of ars) for (const r of res) for (const mult of [8, 16, 32]) dims.push({ aspect_ratio: a ?? null, resolution: r ?? null, multiple: mult, defaults: { width: 832, height: 480 }, expect: computeDimensions(a, r, { width: 832, height: 480 }, mult) });
writeFileSync(process.argv[2], JSON.stringify({ canvas, frames, dims }));
