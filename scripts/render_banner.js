// Render assets/banner.html to assets/banner.png and docs/banner.png (needs Playwright and Chromium).
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const root = path.resolve(__dirname, "..");
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 640 }, deviceScaleFactor: 1 });
  await page.goto("file://" + path.join(root, "assets/banner.html"), { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  for (const out of ["assets/banner.png", "docs/banner.png"]) await page.screenshot({ path: path.join(root, out) });
  await browser.close();
})();
