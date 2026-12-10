"""Generate the animated 'What I Work With' craft panel for the profile README.

Usage:  python3 assets/gen_skills.py
Writes assets/skills.svg. Same palette and fonts as gen_banner.py.
"""
import math, pathlib

OUT = pathlib.Path(__file__).resolve().parent / "skills.svg"
W, H = 1200, 270
FONT = '"Segoe UI", -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif'
TILE_W, TILE_H, GAP = 220, 214, 20
TOP = 36

CRAFTS = [  # title, subtitle, accent
    ("Shaders", "Stylised surfaces &amp; looks", "#c77dff"),
    ("Real-time VFX", "Particles, trails, impacts", "#5ee7ff"),
    ("Editor Tooling", "Unity tools for artists", "#ffd166"),
    ("3D", "Assets &amp; scenes", "#7cf29c"),
    ("Breakdowns", "How it's built, step by step", "#ff8fb1"),
]


def icon_shader(cx, cy, col):
    return f'''
<defs>
  <radialGradient id="sph" cx="0.35" cy="0.3" r="0.8">
    <stop offset="0" stop-color="#ffffff"/><stop offset="0.25" stop-color="{col}"/>
    <stop offset="0.8" stop-color="#2a0f5c"/><stop offset="1" stop-color="#12062b"/>
  </radialGradient>
  <linearGradient id="band" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="sphc"><circle cx="{cx}" cy="{cy}" r="40"/></clipPath>
</defs>
<circle cx="{cx}" cy="{cy}" r="40" fill="url(#sph)"/>
<g clip-path="url(#sphc)">
  <rect x="{cx - 90}" y="{cy - 50}" width="30" height="100" fill="url(#band)" transform="skewX(-15)">
    <animate attributeName="x" values="{cx - 110};{cx + 80}" dur="2.6s" repeatCount="indefinite"/>
  </rect>
</g>
<circle cx="{cx}" cy="{cy}" r="40" fill="none" stroke="{col}" stroke-width="2.5" filter="url(#glow)">
  <animate attributeName="stroke-opacity" values="0.4;1;0.4" dur="2.6s" repeatCount="indefinite"/>
</circle>'''


def icon_vfx(cx, cy, col):
    out = [f'<circle cx="{cx}" cy="{cy}" r="10" fill="#fff" filter="url(#glow)">'
           f'<animate attributeName="r" values="6;14;6" dur="1.6s" repeatCount="indefinite"/></circle>']
    for i in range(12):
        a = math.radians(i * 30 + 15)
        dx, dy = math.cos(a), math.sin(a)
        delay = (i % 3) * 0.25
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{col if i % 2 else "#fff"}">'
            f'<animate attributeName="cx" values="{cx + dx * 8:.1f};{cx + dx * 46:.1f}" dur="1.6s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cy" values="{cy + dy * 8:.1f};{cy + dy * 46:.1f}" dur="1.6s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;0" dur="1.6s" begin="{delay}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def gear(cx, cy, r, teeth, col, dur, reverse=False):
    pts = []
    for i in range(teeth * 4):
        a = math.radians(i * 360 / (teeth * 4))
        rr = r if (i % 4) in (0, 1) else r * 0.78
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    spin = f"{'-' if reverse else ''}360"
    return (f'<g><polygon points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="3" stroke-linejoin="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.3:.1f}" fill="none" stroke="{col}" stroke-width="3"/>'
            f'<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};{spin} {cx} {cy}" '
            f'dur="{dur}s" repeatCount="indefinite"/></g>')


def icon_tooling(cx, cy, col):
    return gear(cx - 12, cy + 4, 34, 9, col, 8) + gear(cx + 30, cy - 26, 20, 7, "#fff", 5.3, reverse=True)


def icon_cube(cx, cy, col):
    verts = [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    edges = [(a, b) for a in range(8) for b in range(a + 1, 8)
             if sum(verts[a][k] != verts[b][k] for k in range(3)) == 1]
    frames = 24
    tilt = math.radians(24)

    def proj(v, ang):
        x, y, z = v
        x, z = x * math.cos(ang) - z * math.sin(ang), x * math.sin(ang) + z * math.cos(ang)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        s = 24 * (3.2 / (3.2 + z * 0.6))
        return cx + x * s, cy + y * s

    def path(ang):
        p = [proj(v, ang) for v in verts]
        return " ".join(f"M{p[a][0]:.1f},{p[a][1]:.1f} L{p[b][0]:.1f},{p[b][1]:.1f}" for a, b in edges)

    vals = ";".join(path(2 * math.pi * f / frames / 4) for f in range(frames + 1))  # 90 deg = seamless loop
    return (f'<path d="{path(0)}" fill="none" stroke="{col}" stroke-width="2.5" stroke-linecap="round" filter="url(#glow)">'
            f'<animate attributeName="d" values="{vals}" dur="2s" repeatCount="indefinite"/></path>')


def icon_layers(cx, cy, col):
    out = []
    for i, (c, off) in enumerate(((col, -1), ("#c77dff", 0), ("#5ee7ff", 1))):
        y = cy + off * 6
        out.append(
            f'<g><polygon points="{cx},{y - 20} {cx + 42},{y} {cx},{y + 20} {cx - 42},{y}" fill="{c}" fill-opacity="0.25" '
            f'stroke="{c}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {off * 22};0 {off * 22};0 0" '
            f'keyTimes="0;0.35;0.65;1" dur="3s" repeatCount="indefinite"/></g>')
    return "".join(reversed(out))


ICONS = [icon_shader, icon_vfx, icon_tooling, icon_cube, icon_layers]


def main():
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="Craft: shaders, real-time VFX, editor tooling, 3D, technical breakdowns">',
           '''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#07051a"/><stop offset="1" stop-color="#1c0f4a"/></linearGradient>
  <linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.07"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.02"/></linearGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#9f8bff" fill-opacity="0.18"/></pattern>
</defs>
<style>
  .t { font-family: ''' + FONT + '''; }
  .h { font-size: 21px; font-weight: 800; fill: #fff; }
  .s { font-size: 14px; fill: #b9b0e6; }
  .tile { animation: up .9s cubic-bezier(.2,.8,.2,1) both; }
  @keyframes up { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: none; } }
  @media (prefers-reduced-motion: reduce) { .tile { animation: none; } }
</style>''',
           f'<rect width="{W}" height="{H}" rx="22" fill="url(#bg)"/>',
           f'<rect width="{W}" height="{H}" rx="22" fill="url(#dots)"/>']
    x0 = (W - (5 * TILE_W + 4 * GAP)) / 2
    for i, ((title, sub, col), icon) in enumerate(zip(CRAFTS, ICONS)):
        x = x0 + i * (TILE_W + GAP)
        cx, cy = x + TILE_W / 2, TOP + 74
        out.append(f'<g class="tile" style="animation-delay:{i * 0.12:.2f}s">')
        out.append(f'<rect x="{x}" y="{TOP}" width="{TILE_W}" height="{TILE_H - 16}" rx="18" fill="url(#tile)" '
                   f'stroke="{col}" stroke-opacity="0.45" stroke-width="1.5"/>')
        out.append(f'<rect x="{x + 24}" y="{TOP}" width="{TILE_W - 48}" height="3" rx="1.5" fill="{col}"/>')
        out.append(icon(cx, cy, col))
        out.append(f'<text class="t h" x="{cx}" y="{TOP + 160}" text-anchor="middle">{title}</text>')
        out.append(f'<text class="t s" x="{cx}" y="{TOP + 184}" text-anchor="middle">{sub}</text>')
        out.append('</g>')
    out.append(f'<rect width="{W}" height="{H}" rx="22" fill="none" stroke="#736ec3" stroke-opacity="0.45" stroke-width="2"/>')
    out.append('</svg>')
    OUT.write_text("\n".join(out))
    print(OUT.name)


if __name__ == "__main__":
    main()
