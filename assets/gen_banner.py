"""Generate an animated SVG banner for the GitHub profile README."""
import math, random, sys

W, H = 1200, 320
HORIZON = 190          # y of the vanishing horizon
VPX = W / 2            # vanishing point x
DUR = 1.6              # seconds per grid step
random.seed(7)

out = []
a = out.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Enric Delgado, Technical Artist">')
a('''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#07051a"/>
    <stop offset="0.55" stop-color="#160c3d"/>
    <stop offset="1" stop-color="#32018a"/>
  </linearGradient>
  <radialGradient id="sun" cx="0.5" cy="1" r="0.9">
    <stop offset="0" stop-color="#b48cff" stop-opacity="0.85"/>
    <stop offset="0.35" stop-color="#736ec3" stop-opacity="0.35"/>
    <stop offset="1" stop-color="#736ec3" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset="0.35" stop-color="#fff" stop-opacity="0.55"/>
    <stop offset="1" stop-color="#fff" stop-opacity="1"/>
  </linearGradient>
  <mask id="floorMask"><rect x="0" y="%d" width="%d" height="%d" fill="url(#fade)"/></mask>
  <linearGradient id="title" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#ffffff"/>
    <stop offset="0.5" stop-color="#d9ccff"/>
    <stop offset="1" stop-color="#9f8bff"/>
  </linearGradient>
  <linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#5ee7ff" stop-opacity="0"/>
    <stop offset="0.25" stop-color="#5ee7ff"/>
    <stop offset="0.75" stop-color="#c77dff"/>
    <stop offset="1" stop-color="#c77dff" stop-opacity="0"/>
  </linearGradient>
  <filter id="glow" x="-20%%" y="-50%%" width="140%%" height="200%%">
    <feGaussianBlur stdDeviation="4" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="glowS" x="-10%%" y="-30%%" width="120%%" height="160%%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="soft"><feGaussianBlur stdDeviation="1.2"/></filter>
  <clipPath id="card"><rect width="%d" height="%d" rx="22"/></clipPath>
</defs>''' % (HORIZON, W, H - HORIZON, W, H))

a('''<style>
  .t { font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif; }
  .name { font-size: 64px; font-weight: 800; letter-spacing: -1px; }
  .role { font-size: 22px; font-weight: 600; fill: #cfc6ff; letter-spacing: 6px; }
  .cyc { font-size: 22px; font-weight: 700; fill: #5ee7ff; opacity: 0; animation: cyc 12s infinite; }
  .c1 { animation-delay: 0s; } .c2 { animation-delay: 3s; } .c3 { animation-delay: 6s; } .c4 { animation-delay: 9s; }
  @keyframes cyc { 0% { opacity: 0; transform: translateY(8px); } 4%, 21% { opacity: 1; transform: translateY(0); } 25%, 100% { opacity: 0; transform: translateY(-8px); } }
  .p { animation: rise linear infinite; }
  @keyframes rise { 0% { transform: translateY(0); opacity: 0; } 15% { opacity: 1; } 100% { transform: translateY(-170px); opacity: 0; } }
  .in { animation: in 1.2s cubic-bezier(.2,.8,.2,1) both; }
  .in2 { animation-delay: .25s; } .in3 { animation-delay: .5s; }
  @keyframes in { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
  @media (prefers-reduced-motion: reduce) { .p, .cyc, .in { animation: none; } .c1 { opacity: 1; } }
</style>''')

a(f'<g clip-path="url(#card)">')
a(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
# horizon glow
a(f'<ellipse cx="{VPX}" cy="{HORIZON}" rx="520" ry="150" fill="url(#sun)"/>')

# ---- perspective checker-floor grid ----
a(f'<g mask="url(#floorMask)" stroke="#9f8bff" stroke-width="1.4" fill="none" opacity="0.75">')
# converging vertical lines
for i in range(-22, 23):
    xb = VPX + i * 90
    a(f'<line x1="{VPX + i * 6:.1f}" y1="{HORIZON}" x2="{xb:.1f}" y2="{H}"/>')
# horizontal lines moving toward the viewer: y = HORIZON + F / z
F = 900.0
Z_FAR, DZ = 30.0, 1.0
N = 30
steps = 8
for k in range(N):
    z0 = Z_FAR - k * DZ
    if z0 - DZ <= 0.9:
        break
    ys = []
    for s in range(steps + 1):
        z = z0 - DZ * s / steps
        ys.append(min(H + 5, HORIZON + (F / z) * 0.135))
    vals = ";".join(f"{y:.2f}" for y in ys)
    a(f'<line x1="0" x2="{W}" y1="{ys[0]:.2f}" y2="{ys[0]:.2f}">'
      f'<animate attributeName="y1" values="{vals}" dur="{DUR}s" repeatCount="indefinite"/>'
      f'<animate attributeName="y2" values="{vals}" dur="{DUR}s" repeatCount="indefinite"/></line>')
a('</g>')

# ---- glowing energy wave (UV-scroll style) ----
def wave_path(phase, amp, y0):
    pts = []
    for x in range(0, W + 1, 12):
        y = y0 + amp * math.sin(x / 95 + phase) * math.sin(x / 400 + 0.6)
        pts.append(f"{x},{y:.1f}")
    return "M" + " L".join(pts)

paths = ";".join(wave_path(p, 14, HORIZON) for p in (0, math.pi / 2, math.pi, 3 * math.pi / 2, 2 * math.pi))
a(f'<path d="{wave_path(0, 14, HORIZON)}" fill="none" stroke="url(#wave)" stroke-width="2.5" filter="url(#glow)" opacity="0.9">'
  f'<animate attributeName="d" values="{paths}" dur="6s" repeatCount="indefinite"/></path>')

# ---- rising particles ----
for _ in range(38):
    x = random.uniform(20, W - 20)
    y = random.uniform(HORIZON + 10, H + 10)
    r = random.uniform(0.8, 2.4)
    d = random.uniform(4, 9)
    delay = random.uniform(-9, 0)
    col = random.choice(["#5ee7ff", "#c77dff", "#ffffff", "#9f8bff"])
    a(f'<circle class="p" cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{col}" filter="url(#soft)" '
      f'style="animation-duration:{d:.1f}s;animation-delay:{delay:.1f}s"/>')

# ---- text ----
a(f'<g class="t" text-anchor="middle">')
a(f'<text class="role in" x="{VPX}" y="56">TECHNICAL ARTIST</text>')
a(f'<text class="name in in2" x="{VPX}" y="122" fill="url(#title)" filter="url(#glowS)">Enric Delgado</text>')
for i, word in enumerate(["Shaders", "VFX", "Unity Tooling", "Technical Breakdowns"], 1):
    a(f'<text class="cyc c{i}" x="{VPX}" y="160">{word}</text>')
a('</g>')

a(f'<rect width="{W}" height="{H}" rx="22" fill="none" stroke="#736ec3" stroke-opacity="0.45" stroke-width="2"/>')
a('</g></svg>')

open(sys.argv[1], "w").write("\n".join(out))
