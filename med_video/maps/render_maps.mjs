// Render the generated map pages to 1350x2400 PNGs. Usage: node render_maps.mjs <html dir> <png out dir>
import { createRequire } from "module";
import fs from "fs"; import path from "path";
const require = createRequire("/usr/lib/node_modules/");
const { chromium } = require("playwright");
const [dir, out] = process.argv.slice(2);
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1350, height: 2400 } });
for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".html"))) {
  await p.goto("file://" + path.resolve(dir, f)); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(out, f.replace(".html", ".png")) });
}
await b.close();
