"""Render a vertical (1080x1920 viewBox) vector map of China/Taiwan from Natural Earth 1:50m (public domain)."""
import json, math
d = json.load(open("assets/footage/naturalearth/ne_50m_admin_0_countries.geojson"))
W, H, K = 1080, 1920, 62.0          # px per degree latitude
CLON, CLAT = 117.5, 27.0
COS = math.cos(math.radians(CLAT))
def P(lon, lat): return (W / 2 + (lon - CLON) * K * COS, H / 2 - (lat - CLAT) * K)
def ring(r):
    pts = [P(*c) for c in r]
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z"
def geom_path(g):
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return "".join(ring(r) for poly in polys for r in poly)
style = {"China": 'fill="#3a1c22" stroke="#e2484f" stroke-width="3"', "Taiwan": 'fill="#F5B700" stroke="#fff6cc" stroke-width="3" filter="url(#glow)"'}
paths = []
for f in d["features"]:
    n = f["properties"]["NAME"]
    minx, miny, maxx, maxy = f.get("bbox") or [0, 0, 0, 0]
    if n not in style and n not in ("Vietnam", "Laos", "Myanmar", "Philippines", "Japan", "South Korea", "North Korea", "Mongolia", "Thailand", "Cambodia", "India", "Bhutan", "Nepal", "Bangladesh", "Malaysia", "Brunei", "Indonesia", "Russia"):
        continue
    attrs = style.get(n, 'fill="#1b2433" stroke="#33415a" stroke-width="2"')
    paths.append((n in style, f'<path id="c-{n.replace(" ", "_")}" d="{geom_path(f["geometry"])}" {attrs}/>'))
paths.sort(key=lambda p: p[0])  # highlighted on top
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
 <radialGradient id="sea" cx="62%" cy="58%" r="80%"><stop offset="0" stop-color="#0d2a44"/><stop offset="1" stop-color="#050b14"/></radialGradient>
 <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <pattern id="grid" width="62" height="62" patternUnits="userSpaceOnUse"><path d="M62 0H0V62" fill="none" stroke="#ffffff" stroke-opacity="0.05" stroke-width="1"/></pattern>
</defs>
<rect width="{W}" height="{H}" fill="url(#sea)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>
{"".join(p for _, p in paths)}
</svg>'''
open("assets/footage/map_china_taiwan.svg", "w").write(svg)
tw = P(121.0, 23.7); cn = P(112.5, 30.5)
json.dump({"taiwan_px": tw, "china_label_px": cn, "viewbox": [W, H]}, open("assets/footage/map_china_taiwan.json", "w"))
print("taiwan at", tw, "china label at", cn, "bytes", len(svg))
