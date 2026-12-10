"""Turn gameplay videos into looping portrait GIF cards for the profile README.

Usage:  python3 assets/gen_video_cards.py

Needs ffmpeg and ImageMagick (`magick`). Reads the videos listed in CARDS from
assets/games/src/ (kept out of git) and writes assets/games/<slug>.gif.
Each card is a die-cut sticker: cream border with an ink outline and a hard
shadow, the clip in an inset window and the title on a tilted acid label.
Matches the sticker style of the banner (see poster.py for the palette).
"""
import pathlib, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "games" / "src"
OUT = ROOT / "games"
W, H = 240, 426          # card size (9:16), without the shadow
SHADOW = (7, 8)          # hard ink shadow offset
CW, CH = W + SHADOW[0] + 1, H + SHADOW[1] + 1   # GIF canvas
INSET = 12               # cream border around the clip
VW, VH = W - 2 * INSET, H - 2 * INSET           # clip window
FPS = 10
RADIUS = 16
FONT = str(ROOT / "fonts" / "BowlbyOne-Regular.ttf")
INK, PAPER, ACID, VIOLET = "#150A2B", "#FFF3E6", "#D8FF3C", "#6527BE"

# slug, title, source video, clip start (s), clip length (s), crop y-offset as
# a fraction of the leftover height (0 = top, 0.5 = centre, 1 = bottom),
# optional zoom (>1 crops tighter, e.g. to hide debug text at the edges)
CARDS = [
    ("hexa-swap",        "Hexa Swap",        "1-hexaswap.mp4",             0.0, 3.4, 1.0, 1.15),
    ("puzzle-solitaire", "Puzzle Solitaire", "2-puzzlesolitaire.mp4",      8.5, 4.5, 0.5),
    ("drop-merge",       "Drop Merge",       "3-dropmerge.mp4",            6.0, 4.5, 0.5),
    ("puzzle-guesser",   "Puzzle Guesser",   "4-puzzlematchsolitaire.mp4", 24.5, 5.0, 0.5),
    ("brilliant-blast",  "Brilliant Blast",  "5-brilliantblast.mp4",       0.0, 6.0, 0.5),
    ("angry-smash",      "Angry Smash",      "6-angrysmash.mp4",           0.0, 5.6, 0.5),
    ("beach-smash",      "Beach Smash",      "7-beachsmash.mp4",           0.0, 3.2, 0.5),
    ("crafty-smash",     "Crafty Smash",     "8-craftysmash.mp4",          3.0, 5.5, 0.5),
    ("brick-smash",      "Brick Smash",      "9-bricksmash.mp4",           14.0, 5.0, 0.1),
]


def run(*cmd):
    subprocess.run(cmd, check=True)


def make_frame(title, path, tmp):
    """Transparent PNG laid over the clip: sticker body with a window cut out, plus the label."""
    text, label = tmp / "text.png", tmp / "label.png"
    run("magick", "-background", "none", "-font", FONT, "-pointsize", "19", "-fill", INK,
        "label:" + title.upper(), "-trim", "+repage", str(text))
    tw, th = (int(v) for v in subprocess.check_output(
        ["magick", "identify", "-format", "%w %h", str(text)]).split())
    pw, ph = tw + 30, th + 22
    run("magick", "-size", f"{pw + 6}x{ph + 6}", "xc:none",
        "-fill", INK, "-draw", f"roundrectangle 5,6 {pw + 4},{ph + 5} 10,10",
        "-fill", ACID, "-stroke", INK, "-strokewidth", "3",
        "-draw", f"roundrectangle 1.5,1.5 {pw - 1.5},{ph - 1.5} 10,10",
        str(text), "-gravity", "NorthWest", "-geometry", f"+15+{(ph - th) // 2 + 1}", "-composite",
        "-background", "none", "-rotate", "-3", str(label))
    win = f"roundrectangle {INSET},{INSET} {INSET + VW - 1},{INSET + VH - 1} {RADIUS - 6},{RADIUS - 6}"
    run("magick", "-size", f"{CW}x{CH}", "xc:none",
        # hard shadow + cream body with ink outline
        "-fill", INK, "-draw", f"roundrectangle {SHADOW[0]},{SHADOW[1]} {W - 1 + SHADOW[0]},{H - 1 + SHADOW[1]} {RADIUS},{RADIUS}",
        "-fill", PAPER, "-stroke", INK, "-strokewidth", "3",
        "-draw", f"roundrectangle 1.5,1.5 {W - 2.5},{H - 2.5} {RADIUS},{RADIUS}",
        # punch the clip window
        "(", "-size", f"{CW}x{CH}", "xc:none", "-fill", "white", "-draw", win, ")",
        "-compose", "DstOut", "-composite", "-compose", "Over",
        "-fill", "none", "-stroke", INK, "-strokewidth", "3", "-draw", win,
        str(label), "-gravity", "South", "-geometry", f"+0+{SHADOW[1] + 18}", "-composite",
        str(path))


def build(slug, title, video, start, length, yfrac, tmp, zoom=1.0):
    frame = tmp / f"{slug}-frame.png"
    make_frame(title, frame, tmp)
    # crop to the window's aspect (phone videos lose top/bottom, tablet videos lose
    # the sides), scale, drop into the window on a transparent canvas, frame on top
    r = f"{VW}/{VH}"
    crop = f"crop='min(iw,ih*{r})/{zoom}':'min(ih,iw/({r}))/{zoom}':'(iw-ow)/2':'(ih-oh)*{yfrac}'"
    graph = (f"[0:v]{crop},scale={VW}:{VH}:flags=lanczos,fps={FPS},format=rgba[v];"
             f"[2:v][v]overlay={INSET}:{INSET}[c];[c][1:v]overlay=0:0,split[a][b];"
             f"[a]palettegen=max_colors=128:stats_mode=full:reserve_transparent=1[p];"
             f"[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle:alpha_threshold=128")
    out = OUT / f"{slug}.gif"
    run("ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(length), "-i", str(SRC / video),
        "-loop", "1", "-t", str(length), "-i", str(frame),
        "-f", "lavfi", "-t", str(length), "-i", f"color=c=black@0.0:s={CW}x{CH}:r={FPS},format=rgba",
        "-filter_complex", graph, "-loop", "0", str(out))
    print(f"{out.name:24s} {out.stat().st_size / 1e6:5.2f} MB")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        for card in CARDS:
            slug, title, video, start, length, yfrac, *zoom = card
            build(slug, title, video, start, length, yfrac, pathlib.Path(t), *zoom)
