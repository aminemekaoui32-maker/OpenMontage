// Plan-B maps of the Messinian salinity crisis, drawn from Natural Earth land data (public domain,
// via the `world-atlas` npm package). Arabic labels. Writes <out>/<name>.html, rendered to PNG by render_maps.mjs.
// Usage: node gen_maps.mjs <node_modules dir> <out dir> <fonts dir>
import fs from "fs";
import path from "path";
import { createRequire } from "module";
const [nm, out, fonts] = process.argv.slice(2);
const require = createRequire(path.join(nm, "x.js"));
const { geoMercator, geoPath } = require("d3-geo");
const topo = require("topojson-client");
const world = JSON.parse(fs.readFileSync(path.join(nm, "world-atlas/land-50m.json")));
const land = topo.feature(world, world.objects.land);

const W = 1350, H = 2400;
const proj = geoMercator().center([2.2, 37.0]).scale(3000).translate([W / 2, H / 2]);
const gp = geoPath(proj);
const P = (lon, lat) => proj([lon, lat]).map((v) => v.toFixed(1)).join(",");
const poly = (pts) => "M" + pts.map(([a, b]) => P(a, b)).join("L") + "Z";
const line = (pts) => "M" + pts.map(([a, b]) => P(a, b)).join("L");

// Mediterranean basin (east of Gibraltar), land is painted over it
const MED = poly([[-5.6, 35.4], [-5.6, 36.3], [-1.5, 41.8], [2.6, 42.3], [2.6, 46.2], [26, 46.2], [26, 40.8],
  [37, 40.8], [37, 29.5], [-5.6, 29.5]]);
const GIB_BRIDGE = poly([[-6.4, 35.75], [-5.2, 35.75], [-5.2, 36.25], [-6.4, 36.25]]);
const RIF = line([[-6.9, 34.4], [-6.0, 34.55], [-5.0, 34.75], [-4.2, 35.0], [-3.4, 35.25]]);
const BETIC = line([[-6.6, 37.1], [-5.4, 37.35], [-4.2, 37.55], [-2.9, 37.75], [-1.9, 37.6]]);
const lakes = [[5, 39.3, 85, 45], [12.2, 39.6, 55, 35], [18.3, 35.4, 95, 50], [3, 37.6, 40, 22]]
  .map(([lo, la, rx, ry]) => { const [x, y] = proj([lo, la]); return `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="#3a8fc4" opacity=".9"/>`; }).join("");
const arrow = (() => {
  const a = proj([-9.5, 35.95]), b = proj([-3.8, 36.05]);
  return `<path d="M${a[0]},${a[1]} L${b[0]},${b[1]}" stroke="#F5B700" stroke-width="34" stroke-linecap="round"/>
  <path d="M${b[0] + 70},${b[1]} l-95,-62 l0,124 z" fill="#F5B700"/>`;
})();
const label = (lon, lat, txt, size = 46, fill = "#fff", weight = 700) => {
  const [x, y] = proj([lon, lat]);
  return `<text x="${x}" y="${y}" font-family="Cairo" font-weight="${weight}" font-size="${size}" fill="${fill}" text-anchor="middle"
    stroke="#000" stroke-width="9" paint-order="stroke" direction="rtl">${txt}</text>`;
};
const tag = (txt) => `<g><rect x="${W / 2 - 330}" y="470" width="660" height="110" rx="55" fill="#000" opacity=".55"/>
  <text x="${W / 2}" y="545" font-family="Cairo" font-weight="900" font-size="60" fill="#F5B700" text-anchor="middle" direction="rtl">${txt}</text></g>`;

const SALT = `<pattern id="salt" width="60" height="60" patternUnits="userSpaceOnUse">
  <rect width="60" height="60" fill="#efe9de"/><path d="M0 18 L22 24 L34 8 M22 24 L28 52 L60 44 M34 8 L60 14" stroke="#c9bfae" stroke-width="2.5" fill="none"/></pattern>`;

function svg(body, med) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
  <defs>${SALT}<radialGradient id="oc" cx="40%" cy="45%" r="75%"><stop offset="0" stop-color="#1f6fa3"/><stop offset="1" stop-color="#0b3556"/></radialGradient></defs>
  <rect width="${W}" height="${H}" fill="url(#oc)"/>
  <path d="${MED}" fill="${med}"/>
  ${body.under || ""}
  <path d="${gp(land)}" fill="#cdb98f" stroke="#6b5a3a" stroke-width="2.5"/>
  ${body.over || ""}
  ${label(-7.4, 36.25, "المحيط<tspan x='" + proj([-7.4, 36.25])[0] + "' dy='54'>الأطلسي</tspan>", 46)}
  ${label(-4.6, 32.6, "المغرب", 54, "#fff", 900)}
  ${label(-4.2, 39.8, "إسبانيا", 50, "#fff", 900)}
  ${body.labels || ""}
  ${body.tag ? tag(body.tag) : ""}
</svg>`;
}

const STORY_MAP = {
    over: `<path d="${RIF}" stroke="#1f6fa3" stroke-width="30" fill="none" stroke-linecap="round"/>
           <path d="${BETIC}" stroke="#1f6fa3" stroke-width="26" fill="none" stroke-linecap="round"/>
           <path d="${GIB_BRIDGE}" fill="#cdb98f"/>`,
    labels: label(-3.6, 34.0, "ممر الريف", 42, "#F5B700") + label(8.5, 41.2, "البحر الأبيض المتوسط", 50),
};
const maps = {
  // same map without the top tag: used for the zoom onto the Rif corridor (the tag would be cropped)
  story_maprif: svg(STORY_MAP, "#1f6fa3"),
  story_map: svg({
    over: `<path d="${RIF}" stroke="#1f6fa3" stroke-width="30" fill="none" stroke-linecap="round"/>
           <path d="${BETIC}" stroke="#1f6fa3" stroke-width="26" fill="none" stroke-linecap="round"/>
           <path d="${GIB_BRIDGE}" fill="#cdb98f"/>`,
    labels: label(-3.6, 34.0, "ممر الريف", 42, "#F5B700") + label(8.5, 41.2, "البحر الأبيض المتوسط", 50),
    tag: "قبل 6 مليون سنة",
  }, "#1f6fa3"),
  story_canal: svg({
    over: `<path d="${RIF}" stroke="#8a7a58" stroke-width="30" fill="none" stroke-linecap="round" stroke-dasharray="2 46"/>
           <path d="${BETIC}" stroke="#8a7a58" stroke-width="26" fill="none" stroke-linecap="round" stroke-dasharray="2 46"/>
           <path d="${GIB_BRIDGE}" fill="#cdb98f"/>
           `,
    labels: label(8.5, 41.2, "البحر الأبيض المتوسط", 50),
    tag: "الممرات تسدات",
  }, "#1f6fa3"),
  story_drymap: svg({
    under: lakes,
    over: `<path d="${GIB_BRIDGE}" fill="#cdb98f"/>`,
    labels: label(9.5, 37.0, "صحرا ديال الملحة", 56, "#1a1a1a", 900).replace('stroke="#000"', 'stroke="#fff"'),
    tag: "600 ألف عام ناشف",
  }, "url(#salt)"),
  climax_floodmap: svg({
    under: lakes,
    over: arrow,
    labels: label(-5.4, 37.35, "جبل طارق", 50, "#F5B700", 900) + label(9.5, 37.0, "الماء رجع!", 56, "#fff", 900),
    tag: "قبل 5.3 مليون سنة",
  }, "url(#salt)"),
};
fs.mkdirSync(out, { recursive: true });
for (const [name, s] of Object.entries(maps)) {
  fs.writeFileSync(path.join(out, name + ".html"), `<!doctype html><html><head><meta charset="utf-8"><style>
  @font-face{font-family:Cairo;font-weight:700;src:url('file://${fonts}/Cairo-Bold.ttf')}
  @font-face{font-family:Cairo;font-weight:900;src:url('file://${fonts}/Cairo-Black.ttf')}
  html,body{margin:0}</style></head><body>${s}</body></html>`);
}
console.log("maps:", Object.keys(maps).join(" "));
