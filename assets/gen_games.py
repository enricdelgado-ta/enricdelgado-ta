"""Drawn sticker cards for games that have no gameplay GIF yet; the scene is a
theme-neutral work-in-progress loop (assets/games/<slug>.svg).

Usage:  python3 assets/gen_games.py
Same size and frame as the GIF cards from gen_video_cards.py: cream die-cut border,
ink outline, hard shadow, the scene in an inset window and a tilted acid title label.
Games in NOW get a "NOW BUILDING" sticker. A game that has a .gif is skipped.
"""
import math
import pathlib
from poster import *  # noqa: F401,F403

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "games"
W, H = 240, 426
SX, SY = 7, 8
CW, CH = W + SX + 1, H + SY + 1
INSET, R = 12, 16
VX, VY, VW, VH = INSET, INSET, W - 2 * INSET, H - 2 * INSET


# ------------------------------------------------------------- scenes ---
def gear(cx, cy, r, teeth, fill, dur, rev=False):
    """Sticker gear that turns forever."""
    pts, step = [], 360 / teeth
    for i in range(teeth):
        base = i * step
        for ang, rad in ((base - step * .32, r * .78), (base - step * .18, r), (base + step * .18, r), (base + step * .32, r * .78)):
            a = math.radians(ang)
            pts.append(f"{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}")
    spin = "0" if not rev else "-360"
    end = "360" if not rev else "0"
    return (f'<g><polygon points="{" ".join(pts)}" fill="{fill}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .3:.1f}" fill="{VIOLET}" stroke="{INK}" stroke-width="3"/>'
            f'<animateTransform attributeName="transform" type="rotate" from="{spin} {cx} {cy}" to="{end} {cx} {cy}" '
            f'dur="{dur}s" repeatCount="indefinite"/></g>')


def scene_wip():
    """Theme-neutral work in progress: blocks stack themselves into a dashed outline,
    gears turn, caution tape scrolls. Loops every DUR seconds."""
    DUR = 5
    cx, ground = VX + VW / 2, 282
    bw, bh = 116, 40
    out = [f'<rect x="{VX}" y="{VY}" width="{VW}" height="{VH}" fill="{VIOLET}"/>',
           f'<rect x="{VX}" y="{VY}" width="{VW}" height="{VH}" fill="url(#grid)"/>',
           f'<rect x="{VX}" y="{VY}" width="{VW}" height="{VH}" fill="url(#dotLilac)" opacity="0.35" mask="url(#asphaltFade)"/>']
    # gears
    out.append(gear(VX + 50, VY + 72, 30, 10, ACID, 6))
    out.append(gear(VX + 88, VY + 110, 18, 7, LILAC, 4.2, rev=True))
    # where the build is heading: a dashed outline that marches
    top = ground - 3 * bh
    out.append(f'<rect x="{cx - bw / 2}" y="{top}" width="{bw}" height="{3 * bh}" rx="8" fill="none" stroke="{PAPER}" '
               f'stroke-width="3" stroke-dasharray="10 8" opacity="0.8"><animate attributeName="stroke-dashoffset" '
               f'values="0;-36" dur="1.2s" repeatCount="indefinite"/></rect>')
    out.append(f'<rect x="{VX + 20}" y="{ground}" width="{VW - 40}" height="4" rx="2" fill="{PAPER}"/>')
    # blocks drop in one by one, squash, hold, then clear for the next round
    for i, (fill, w) in enumerate(((PAPER, bw), (ACID, bw - 14), (PINK, bw - 28))):
        y = ground - (i + 1) * bh
        t0 = 0.06 + i * 0.17
        kt = [0, t0, t0 + .08, t0 + .11, t0 + .14, .84, .92, 1]
        ty = ["0 -420", "0 -420", "0 6", "0 -5", "0 0", "0 0", "0 0", "0 -420"]
        op = ["1", "1", "1", "1", "1", "1", "0", "0"]
        kts = ";".join(f"{k:.2f}" for k in kt)
        out.append(
            f'<g><g><rect x="{cx - w / 2 + 5}" y="{y + 5}" width="{w}" height="{bh - 2}" rx="8" fill="{INK}"/>'
            f'<rect x="{cx - w / 2}" y="{y}" width="{w}" height="{bh - 2}" rx="8" fill="{fill}" stroke="{INK}" stroke-width="3"/>'
            f'<rect x="{cx - w / 2 + 10}" y="{y + 8}" width="{w * .35:.0f}" height="6" rx="3" fill="#fff" opacity="0.7"/>'
            f'<animate attributeName="opacity" values="{";".join(op)}" keyTimes="{kts}" dur="{DUR}s" repeatCount="indefinite"/></g>'
            f'<animateTransform attributeName="transform" type="translate" values="{";".join(ty)}" keyTimes="{kts}" '
            f'dur="{DUR}s" repeatCount="indefinite" calcMode="spline" '
            f'keySplines="0 0 1 1;.5 0 1 1;.2 0 .4 1;.4 0 .6 1;0 0 1 1;0 0 1 1;0 0 1 1"/></g>')
    # a sparkle when the build completes
    out.append(f'<g opacity="0">{sparkle(cx + bw / 2 + 4, top - 4, 13, ACID, sw=2.5)}'
               f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.48;.52;.8;.86;1" dur="{DUR}s" repeatCount="indefinite"/></g>')
    # caution tape across the lower third
    out.append(f'<g transform="rotate(-7 {cx} 318)">'
               f'<rect x="{VX - 40}" y="300" width="{VW + 80}" height="34" fill="{ACID}" stroke="{INK}" stroke-width="3"/>'
               f'<rect x="{VX - 40}" y="300" width="{VW + 80}" height="34" fill="url(#tape)"/>'
               f'<rect x="{cx - 76}" y="306" width="152" height="22" rx="11" fill="{INK}"/>'
               f'<text x="{cx}" y="321" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="800" '
               f'fill="{ACID}" letter-spacing="1.2">WORK IN PROGRESS</text></g>')
    return "".join(out)


GAMES = [("bump-and-park", "BUMP & PARK", scene_wip)]
NOW = {"bump-and-park"}


def label(title):
    tw = len(title) * 13.6
    pw, ph = tw + 30, 40
    x, y = (W - pw) / 2, H - SY - 52
    return (f'<g transform="rotate(-3 {W / 2} {y + ph / 2})">'
            f'<rect x="{x + 5}" y="{y + 6}" width="{pw}" height="{ph}" rx="10" fill="{INK}"/>'
            f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" rx="10" fill="{ACID}" stroke="{INK}" stroke-width="3"/>'
            f'<text x="{W / 2}" y="{y + 28}" text-anchor="middle" font-family="Bowlby" font-size="19" fill="{INK}" '
            f'textLength="{tw:.0f}" lengthAdjust="spacingAndGlyphs">{title.replace("&", "&amp;")}</text></g>')


def now_badge():
    return (f'<g transform="translate({W - 30} 44) rotate(8)"><g class="slap" style="animation-delay:.3s"><g class="hop">'
            f'<rect x="-108" y="-14" width="134" height="32" rx="16" fill="{INK}"/>'
            f'<rect x="-112" y="-18" width="134" height="32" rx="16" fill="{PINK}" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="-97" cy="-2" r="5" fill="{ACID}" stroke="{INK}" stroke-width="2">'
            f'<animate attributeName="opacity" values="1;.2;1" dur="1.2s" repeatCount="indefinite"/></circle>'
            f'<text x="-86" y="3" font-family="{MONO}" font-size="12" font-weight="800" fill="{INK}" '
            f'letter-spacing="0.8">NOW BUILDING</text></g></g></g>')


def build(slug, title, scene):
    win = f'<rect x="{VX}" y="{VY}" width="{VW}" height="{VH}" rx="{R - 6}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}" role="img" aria-label="{title.title().replace("&", "&amp;")}">
<defs><style>{fonts_css("Bowlby")}{BASE_CSS}{STICKER_CSS}</style>
{halftone_defs("dotLilac", LILAC, 8, 2.6)}
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24,0 H0 V24" fill="none" stroke="{LILAC}" stroke-width="1" opacity="0.3"/></pattern>
<pattern id="tape" width="28" height="34" patternUnits="userSpaceOnUse" patternTransform="skewX(-35)"><rect width="13" height="34" fill="{INK}"/>
<animateTransform attributeName="patternTransform" type="translate" from="0 0" to="28 0" dur="1s" repeatCount="indefinite" additive="sum"/></pattern>{halftone_fade_mask("asphaltFade", VX + VW, VY, 330)}
<clipPath id="win">{win}</clipPath></defs>
<rect x="{SX}" y="{SY}" width="{W}" height="{H}" rx="{R}" fill="{INK}"/>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="{R}" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>
<g clip-path="url(#win)">{scene()}</g>
<rect x="{VX}" y="{VY}" width="{VW}" height="{VH}" rx="{R - 6}" fill="none" stroke="{INK}" stroke-width="3"/>
{label(title)}
{now_badge() if slug in NOW else ""}
</svg>'''


if __name__ == "__main__":
    for slug, title, scene in GAMES:
        if (OUT / f"{slug}.gif").exists():
            print(f"skip {slug} (has a GIF)")
            continue
        (OUT / f"{slug}.svg").write_text(build(slug, title, scene))
        print(f"games/{slug}.svg {(OUT / f'{slug}.svg').stat().st_size // 1024} KB")
