"""Turn gameplay videos into looping portrait GIF cards for the profile README.

Usage:  python3 assets/gen_video_cards.py

Needs ffmpeg and ImageMagick (`magick`). Reads the videos listed in CARDS from
assets/games/src/ (kept out of git) and writes assets/games/<slug>.gif.
Each card is a short 9:16 clip with a bottom scrim, the game title and
rounded corners, matching the SVG cards made by gen_games.py.
"""
import pathlib, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "games" / "src"
OUT = ROOT / "games"
W, H = 240, 426          # card size (9:16)
FPS = 10
RADIUS = 14
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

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


def make_overlay(title, path):
    """Transparent PNG: dark gradient at the bottom plus the title."""
    run("magick", "-size", f"{W}x{H}", "xc:none",
        "(", "-size", f"{W}x{int(H * 0.38)}", "gradient:#00000000-#000000d0", ")",
        "-gravity", "South", "-composite",
        "-font", FONT, "-pointsize", "24", "-fill", "#00000080",
        "-annotate", "+1+19", title,
        "-fill", "white", "-annotate", "+0+20", title,
        str(path))


def make_mask(path):
    """White rounded rectangle on black: becomes the card's alpha channel."""
    run("magick", "-size", f"{W}x{H}", "xc:black", "-fill", "white",
        "-draw", f"roundrectangle 0,0 {W - 1},{H - 1} {RADIUS},{RADIUS}", str(path))


def build(slug, title, video, start, length, yfrac, tmp, zoom=1.0):
    overlay, mask = tmp / f"{slug}-ov.png", tmp / "mask.png"
    make_overlay(title, overlay)
    if not mask.exists():
        make_mask(mask)
    # crop to 9:16 (phone videos lose top/bottom, tablet videos lose the sides),
    # scale, add overlay, cut corners
    crop = f"crop='min(iw,ih*9/16)/{zoom}':'min(ih,iw*16/9)/{zoom}':'(iw-ow)/2':'(ih-oh)*{yfrac}'"
    graph = (f"[0:v]{crop},scale={W}:{H}:flags=lanczos,fps={FPS},format=rgba[v];"
             f"[v][1:v]overlay=0:0[o];[2:v]format=gray[m];[o][m]alphamerge,split[a][b];"
             f"[a]palettegen=max_colors=128:stats_mode=diff:reserve_transparent=1[p];"
             f"[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle:alpha_threshold=128")
    out = OUT / f"{slug}.gif"
    run("ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(length), "-i", str(SRC / video),
        "-loop", "1", "-t", str(length), "-i", str(overlay),
        "-loop", "1", "-t", str(length), "-i", str(mask),
        "-filter_complex", graph, "-loop", "0", str(out))
    print(f"{out.name:24s} {out.stat().st_size / 1e6:5.2f} MB")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t:
        for card in CARDS:
            slug, title, video, start, length, yfrac, *zoom = card
            build(slug, title, video, start, length, yfrac, pathlib.Path(t), *zoom)
