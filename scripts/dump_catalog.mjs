// Dump Fuobe's preset catalog (motions, effects, apps) and its model routes to one JSON file.
//
//   npm i --no-save esbuild
//   node scripts/dump_catalog.mjs /path/to/Fuobe build/catalog.json
//
// The catalog is TypeScript with path aliases, so it is bundled with esbuild first.
import { build } from "esbuild";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [fuobe, out] = process.argv.slice(2);
if (!fuobe || !out) {
  console.error("usage: node scripts/dump_catalog.mjs <fuobe checkout> <out.json>");
  process.exit(2);
}
const root = resolve(fuobe);
const dir = mkdtempSync(join(tmpdir(), "harness-catalog-"));
const entry = join(dir, "entry.ts");
writeFileSync(
  entry,
  `import { MOTIONS, EFFECTS } from ${JSON.stringify(join(root, "src/lib/catalog/motions"))};
import { APPS } from ${JSON.stringify(join(root, "src/lib/catalog/apps"))};
import { MODELS } from ${JSON.stringify(join(root, "src/lib/catalog/models"))};
import { writeFileSync } from "node:fs";
writeFileSync(process.argv[2], JSON.stringify({ MOTIONS, EFFECTS, APPS, MODELS }));
`,
);
const bundle = join(dir, "bundle.cjs");
await build({ entryPoints: [entry], bundle: true, platform: "node", outfile: bundle, tsconfig: join(root, "tsconfig.json"), logLevel: "error" });
process.argv[2] = resolve(out);
await import(pathToFileURL(bundle).href);
console.log(`wrote ${out}`);
