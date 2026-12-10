"""Generate animated game cards for the profile README.

Usage:  python3 assets/gen_games.py

Writes assets/games/<slug>.svg for every game below that has no gameplay GIF
card (see gen_video_cards.py); those GIFs take priority.
To use a real screenshot or key art instead of the generated motif, drop an
image named <slug>.png / .jpg / .webp into assets/games/src/ and re-run: it is
embedded in the card (GitHub can't load external images inside an SVG).
Keep source images small (~600px wide, < 300 KB) so the cards load fast.
"""
import base64, math, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "games"
SRC = OUT / "src"
W, H = 480, 300
FONT = '"Segoe UI", -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif'


# ---------------------------------------------------------------- motifs ---
# Each motif draws inside a W x H canvas and may animate with SMIL / CSS.

def hexagon(cx, cy, r, **attrs):
    pts = " ".join(f"{cx + r * math.cos(math.radians(60 * i + 30)):.1f},"
                   f"{cy + r * math.sin(math.radians(60 * i + 30)):.1f}" for i in range(6))
    extra = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<polygon points="{pts}" {extra}/>'


def m_hexa_swap():
    out, r = [], 30
    cols = ["#ff6b9a", "#ffd166", "#5ee7ff", "#a78bfa", "#7cf29c"]
    rnd = random.Random(1)
    for row in range(5):
        for col in range(9):
            cx = 40 + col * r * 1.75 + (row % 2) * r * 0.87
            cy = 30 + row * r * 1.5
            out.append(hexagon(cx, cy, r - 3, fill=rnd.choice(cols), opacity="0.9",
                               stroke="#ffffff", stroke_opacity="0.35", stroke_width="2"))
    # two highlighted hexes swapping places
    a, b = (240 - 26, 120), (240 + 26, 120)
    for (x0, y0), (x1, y1), col in ((a, b, "#ffffff"), (b, a, "#ffe14d")):
        out.append(f'<g>{hexagon(0, 0, 30, fill=col, stroke="#2b1055", stroke_width="4")}'
                   f'<animateTransform attributeName="transform" type="translate" '
                   f'values="{x0} {y0};{x0} {y0};{x1} {y1};{x1} {y1};{x0} {y0}" '
                   f'keyTimes="0;0.3;0.5;0.8;1" dur="3s" repeatCount="indefinite"/></g>')
    return "".join(out)


def block(x, y, n, col, size=62):
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="12" fill="{col}" '
            f'stroke="#ffffff" stroke-opacity="0.5" stroke-width="3"/>'
            f'<text x="{x + size / 2}" y="{y + size / 2 + 10}" text-anchor="middle" '
            f'font-family=\'{FONT}\' font-size="28" font-weight="800" fill="#fff">{n}</text>')


def m_drop_merge():
    out = []
    cols = {2: "#5ee7ff", 4: "#7c83ff", 8: "#ff8fb1", 16: "#ffb347", 32: "#7cf29c"}
    out.append('<g transform="translate(0 -40)">')
    stack = [(118, 2), (186, 8), (254, 16), (322, 4)]
    for x, n in stack:
        out.append(block(x, 170, n, cols[n]))
    for x, n in [(118, 4), (322, 32)]:
        out.append(block(x, 102, n, cols[n]))
    # falling block that merges into the 8
    out.append(f'<g>{block(186, 0, 8, cols[8])}'
               f'<animateTransform attributeName="transform" type="translate" '
               f'values="0 -80;0 102;0 102" keyTimes="0;0.45;1" dur="2.6s" '
               f'calcMode="spline" keySplines=".5 0 1 1;0 0 1 1" repeatCount="indefinite"/>'
               f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.45;0.55;1" '
               f'dur="2.6s" repeatCount="indefinite"/></g>')
    out.append(f'<circle cx="217" cy="201" r="10" fill="none" stroke="#fff" stroke-width="4">'
               f'<animate attributeName="r" values="0;0;60;60" keyTimes="0;0.45;0.7;1" dur="2.6s" repeatCount="indefinite"/>'
               f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;0.45;0.7;1" dur="2.6s" repeatCount="indefinite"/></circle></g>')
    return "".join(out)


def card(x, y, rot, suit, val, col):
    return (f'<g transform="translate({x} {y}) rotate({rot})">'
            f'<rect x="-42" y="-60" width="84" height="120" rx="9" fill="#fffdf7" '
            f'stroke="#2b2b40" stroke-opacity="0.25" stroke-width="2"/>'
            f'<text x="-30" y="-34" font-family=\'{FONT}\' font-size="22" font-weight="800" fill="{col}">{val}</text>'
            f'<text x="0" y="22" text-anchor="middle" font-size="44" fill="{col}">{suit}</text></g>')


def m_puzzle_solitaire():
    out = []
    fan = [(-36, "♠", "A", "#1d1d3a"), (-18, "♥", "K", "#e63962"),
           (0, "♣", "Q", "#1d1d3a"), (18, "♦", "J", "#e63962"), (36, "♥", "10", "#e63962")]
    out.append('<g transform="translate(240 190) scale(1.35)">')
    for i, (rot, s, v, c) in enumerate(fan):
        out.append(f'<g><animateTransform attributeName="transform" type="rotate" '
                   f'values="0;{rot};{rot};0" keyTimes="0;0.3;0.8;1" dur="4s" repeatCount="indefinite"/>'
                   f'{card(0, -30, 0, s, v, c)}</g>')
    out.append('</g>')
    return "".join(out)


def m_puzzle_guesser():
    out = []
    rnd = random.Random(4)
    cols = ["#5ee7ff", "#7c83ff", "#c77dff", "#ff8fb1"]
    for row in range(4):
        for col in range(7):
            if (row, col) == (1, 3) or (row, col) == (2, 3):
                continue
            x, y = 30 + col * 62, 10 + row * 62
            out.append(f'<rect x="{x}" y="{y}" width="56" height="56" rx="10" fill="{rnd.choice(cols)}" opacity="0.55"/>')
    out.append(f'<rect x="216" y="72" width="56" height="118" rx="12" fill="none" stroke="#fff" '
               f'stroke-width="3" stroke-dasharray="8 6"><animate attributeName="stroke-dashoffset" '
               f'values="0;28" dur="1s" repeatCount="indefinite"/></rect>')
    out.append(f'<text x="244" y="152" text-anchor="middle" font-family=\'{FONT}\' font-size="72" '
               f'font-weight="900" fill="#ffe14d">?<animate attributeName="opacity" values="1;0.35;1" '
               f'dur="1.6s" repeatCount="indefinite"/></text>')
    return "".join(out)


def gem(cx, cy, s, col):
    return (f'<g transform="translate({cx} {cy}) scale({s})">'
            f'<polygon points="-30,-10 -15,-28 15,-28 30,-10 0,30" fill="{col}"/>'
            f'<polygon points="-30,-10 -15,-28 15,-28 30,-10" fill="#ffffff" opacity="0.35"/>'
            f'<polygon points="-15,-10 0,-28 15,-10 0,30" fill="#ffffff" opacity="0.18"/></g>')


def m_brilliant_blast():
    out = []
    rnd = random.Random(9)
    cols = ["#ff4d8d", "#5ee7ff", "#ffd166", "#7cf29c", "#b388ff"]
    for row in range(3):
        for col in range(7):
            out.append(gem(54 + col * 62, 46 + row * 70, 0.85, rnd.choice(cols)))
    # central blast
    out.append('<g transform="translate(240 116)">')
    for i in range(12):
        ang = i * 30
        out.append(f'<line x1="0" y1="0" x2="0" y2="-70" stroke="#fff" stroke-width="5" '
                   f'stroke-linecap="round" transform="rotate({ang})">'
                   f'<animate attributeName="y2" values="-10;-90;-90" keyTimes="0;0.4;1" dur="1.8s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="1;0;0" keyTimes="0;0.5;1" dur="1.8s" repeatCount="indefinite"/></line>')
    out.append('<circle r="26" fill="#fff"><animate attributeName="r" values="8;40;8" dur="1.8s" repeatCount="indefinite"/>'
               '<animate attributeName="opacity" values="1;0;1" dur="1.8s" repeatCount="indefinite"/></circle></g>')
    return "".join(out)


def smash_burst(cx, cy, col):
    pts = []
    for i in range(16):
        r = 70 if i % 2 == 0 else 34
        a = math.radians(i * 22.5)
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return (f'<polygon points="{" ".join(pts)}" fill="{col}" opacity="0.9">'
            f'<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};22.5 {cx} {cy}" '
            f'dur="0.9s" repeatCount="indefinite"/></polygon>')


def bouncing(inner, cx, cy):
    return (f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="0 -60;0 0;0 -60" keyTimes="0;0.5;1" dur="1.4s" calcMode="spline" '
            f'keySplines=".5 0 1 1;0 0 .5 1" repeatCount="indefinite"/>'
            f'<g transform="translate({cx} {cy})">{inner}</g></g>')


def m_angry_smash():
    return '<g transform="translate(0 -42)">' + _m_angry_smash() + '</g>'


def _m_angry_smash():
    face = ('<circle r="46" fill="#ff4d4d" stroke="#7a0d1e" stroke-width="5"/>'
            '<path d="M-28,-20 L-8,-10 M28,-20 L8,-10" stroke="#3a0610" stroke-width="7" stroke-linecap="round"/>'
            '<circle cx="-15" cy="2" r="7" fill="#3a0610"/><circle cx="15" cy="2" r="7" fill="#3a0610"/>'
            '<path d="M-18,26 Q0,12 18,26" fill="none" stroke="#3a0610" stroke-width="6" stroke-linecap="round"/>')
    cracks = ''.join(f'<path d="M240,250 l{dx},{dy} l{dx // 2},{dy // 3}" stroke="#fff" stroke-width="3" fill="none" opacity="0.7"/>'
                     for dx, dy in [(-80, -10), (70, -16), (-40, 20), (50, 22), (0, 30)])
    return (smash_burst(240, 230, "#ffd166") + cracks +
            '<rect x="0" y="250" width="480" height="120" fill="#3a0610" opacity="0.5"/>' +
            bouncing(face, 240, 180))


def m_beach_smash():
    return '<g transform="translate(0 -42)">' + _m_beach_smash() + '</g>'


def _m_beach_smash():
    ball = ('<circle r="44" fill="#fff"/>'
            '<path d="M0,-44 A44,44 0 0 1 38,22 L0,0 Z" fill="#ff5a5f"/>'
            '<path d="M38,22 A44,44 0 0 1 -38,22 L0,0 Z" fill="#2ec4f1"/>'
            '<path d="M-38,22 A44,44 0 0 1 0,-44 L0,0 Z" fill="#ffd23f"/>'
            '<circle r="9" fill="#fff"/>')
    waves = ''.join(f'<path d="M-40,{y} q30,-14 60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0 t60,0" '
                    f'fill="none" stroke="#fff" stroke-opacity="{op}" stroke-width="4">'
                    f'<animateTransform attributeName="transform" type="translate" values="0 0;-60 0" '
                    f'dur="{d}s" repeatCount="indefinite"/></path>'
                    for y, op, d in [(70, 0.5, 3), (110, 0.35, 4)])
    return (f'<circle cx="400" cy="60" r="34" fill="#ffe680"/>{waves}'
            '<path d="M0,230 Q240,200 480,230 L480,360 L0,360 Z" fill="#f6d39a"/>' +
            smash_burst(240, 236, "#ffffff") + bouncing(ball, 240, 178))


def m_crafty_smash():
    return '<g transform="translate(0 -42)">' + _m_crafty_smash() + '</g>'


def _m_crafty_smash():
    yarn = ('<circle r="44" fill="#ff8fb1"/>' +
            ''.join(f'<path d="M-40,{o} Q0,{o - 30} 40,{o}" fill="none" stroke="#c2185b" stroke-width="3"/>'
                    for o in (-20, -4, 12, 28)) +
            '<path d="M38,14 q30,10 40,40" fill="none" stroke="#c2185b" stroke-width="3"/>')
    stitches = ('<rect x="20" y="16" width="440" height="268" rx="14" fill="none" stroke="#fff" '
                'stroke-opacity="0.6" stroke-width="3" stroke-dasharray="12 9"/>')
    paper = ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{c}" '
                    f'transform="rotate({r} {x} {y})" opacity="0.85"/>'
                    for x, y, w, h, c, r in [(48, 40, 90, 60, "#ffd166", -8), (360, 46, 80, 70, "#7cf29c", 10),
                                             (60, 200, 70, 50, "#5ee7ff", 6), (370, 190, 70, 56, "#c77dff", -12)])
    return stitches + paper + smash_burst(240, 234, "#fff3c4") + bouncing(yarn, 240, 176)


def m_bump_park():
    out = ['<rect x="0" y="0" width="480" height="300" fill="#2d2f3a"/>']
    for i in range(7):
        x = 30 + i * 62
        out.append(f'<line x1="{x}" y1="0" x2="{x}" y2="90" stroke="#fff" stroke-width="4" opacity="0.8"/>')
        out.append(f'<line x1="{x}" y1="210" x2="{x}" y2="300" stroke="#fff" stroke-width="4" opacity="0.8"/>')
    cols = ["#ff5a5f", "#5ee7ff", "#ffd166", "#7cf29c", "#c77dff", "#ff8fb1"]
    for i, c in enumerate(cols):
        if i == 3:
            continue
        x = 30 + i * 62 + 31
        out.append(car(x, 45, 90, c))
        if i != 1:
            out.append(car(x, 255, 90, cols[(i + 2) % 6]))
    out.append('<line x1="0" y1="150" x2="480" y2="150" stroke="#ffd166" stroke-width="4" stroke-dasharray="22 18" opacity="0.6"/>')
    # hero car drives in, turns and parks in the empty top slot
    out.append(f'<g>{car(0, 0, 0, "#ffffff")}'
               f'<animateMotion dur="3.2s" repeatCount="indefinite" rotate="auto" '
               f'keyPoints="0;1;1" keyTimes="0;0.7;1" calcMode="linear" '
               f'path="M-60,150 L180,150 Q247,150 247,90 L247,45"/></g>')
    return "".join(out)


def car(x, y, rot, col):
    return (f'<g transform="translate({x} {y}) rotate({rot})">'
            f'<rect x="-34" y="-18" width="68" height="36" rx="10" fill="{col}"/>'
            f'<rect x="-8" y="-14" width="22" height="28" rx="5" fill="#1b1d26" opacity="0.55"/>'
            f'<rect x="-30" y="-14" width="10" height="28" rx="3" fill="#1b1d26" opacity="0.35"/></g>')


# ----------------------------------------------------------------- games ---
GAMES = [
    ("bump-and-park", "Bump &amp; Park", ("#1b1d26", "#3b2f63"), m_bump_park),
    ("puzzle-solitaire", "Puzzle Solitaire", ("#0f5132", "#1f8a5b"), m_puzzle_solitaire),
    ("puzzle-guesser", "Puzzle Guesser", ("#1a1240", "#4b2a9a"), m_puzzle_guesser),
    ("brilliant-blast", "Brilliant Blast", ("#200b3b", "#5a1a8a"), m_brilliant_blast),
    ("drop-merge", "Drop Merge", ("#10163a", "#2a3f9a"), m_drop_merge),
    ("hexa-swap", "Hexa Swap", ("#2b1055", "#7a2e8e"), m_hexa_swap),
    ("angry-smash", "Angry Smash", ("#3a0610", "#b3261e"), m_angry_smash),
    ("beach-smash", "Beach Smash", ("#0077b6", "#48cae4"), m_beach_smash),
    ("crafty-smash", "Crafty Smash", ("#6d3b8c", "#e07a9f"), m_crafty_smash),
]


NOW = {"bump-and-park"}  # games currently in development get a badge


def find_image(slug):
    for ext, mime in ((".png", "image/png"), (".jpg", "image/jpeg"), (".jpeg", "image/jpeg"), (".webp", "image/webp")):
        p = SRC / f"{slug}{ext}"
        if p.exists():
            return mime, base64.b64encode(p.read_bytes()).decode()
    return None


CW, CH = 240, 426   # portrait card size, matching the GIF cards from gen_video_cards.py


def build(slug, title, grad, motif):
    """Portrait card: the landscape motif (W x H) is turned 90 degrees to fill it."""
    img = find_image(slug)
    if img:
        art = (f'<image href="data:{img[0]};base64,{img[1]}" x="0" y="0" width="{CW}" height="{CH}" '
               f'preserveAspectRatio="xMidYMid slice"/>')
    else:
        s = CH / W
        art = f'<g transform="translate({(CW - H * s) / 2:.1f} {CH}) scale({s:.4f}) rotate(-90)">{motif()}</g>'
    badge = ""
    if slug in NOW:
        badge = (f'<g transform="translate({CW - 146} 14)"><rect width="132" height="26" rx="13" fill="#ffd166"/>'
                 f'<circle cx="15" cy="13" r="5" fill="#e63946"><animate attributeName="opacity" values="1;0.2;1" dur="1.2s" repeatCount="indefinite"/></circle>'
                 f'<text x="26" y="18" font-family=\'{FONT}\' font-size="12" font-weight="800" fill="#1b1d26" letter-spacing="0.8">NOW BUILDING</text></g>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}" role="img" aria-label="{title}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{grad[0]}"/><stop offset="1" stop-color="{grad[1]}"/></linearGradient>
  <linearGradient id="scrim" x1="0" y1="0" x2="0" y2="1"><stop offset="0.62" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.82"/></linearGradient>
  <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="c"><rect width="{CW}" height="{CH}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#c)">
  <rect width="{CW}" height="{CH}" fill="url(#bg)"/>
  {art}
  <rect width="{CW}" height="{CH}" fill="url(#scrim)"/>
  <rect x="-200" y="0" width="100" height="{CH}" fill="url(#shine)" transform="skewX(-20)">
    <animate attributeName="x" values="-260;-260;560" keyTimes="0;0.7;1" dur="5s" repeatCount="indefinite"/>
  </rect>
  {badge}
  <text x="{CW / 2}" y="{CH - 20}" text-anchor="middle" font-family='{FONT}' font-size="22" font-weight="800" fill="#fff">{title}</text>
</g>
</svg>'''


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    SRC.mkdir(exist_ok=True)
    for slug, title, grad, motif in GAMES:
        if (OUT / f"{slug}.gif").exists():   # a gameplay GIF card replaces the drawn art
            continue
        (OUT / f"{slug}.svg").write_text(build(slug, title, grad, motif))
        print(f"{slug}.svg", "(image)" if find_image(slug) else "(generated art)")
