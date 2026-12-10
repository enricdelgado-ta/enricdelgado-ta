"""Generate the GitHub activity card (metrics/github-stats.svg) for the profile README.

Usage:  GITHUB_TOKEN=... python3 assets/gen_stats.py
Locally it falls back to `gh auth token`. In CI it runs daily from
.github/workflows/metrics.yml with the METRICS_TOKEN secret.

Privacy: only aggregate numbers and language names are drawn. No repository,
organisation or project names ever end up in the image.
"""
import datetime as dt, json, os, pathlib, subprocess, sys, urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from poster import *  # noqa: E402,F401,F403

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "metrics" / "github-stats.svg"
W, H = 1200, 400
CARD_W, CARD_H, SHADOW = 1184, 384, 12

QUERY = """
{ viewer {
    createdAt
    contributionsCollection {
      restrictedContributionsCount totalCommitContributions
      totalPullRequestContributions totalPullRequestReviewContributions
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount date } } }
    }
    repositories(ownerAffiliations: OWNER, first: 100, isFork: false) {
      nodes { languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
} }"""


def token():
    t = os.environ.get("GITHUB_TOKEN")
    if t:
        return t
    return subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def fetch():
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": QUERY}).encode(),
                                 headers={"Authorization": f"bearer {token()}", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["viewer"]


def streaks(days):
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"]:
            current += 1
        elif i > 0:          # today without contributions yet doesn't break the streak
            break
    return current, longest


def languages(v, top=5):
    total = {}
    for repo in v["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            total.setdefault(n, [0, e["node"]["color"] or "#9f8bff"])[0] += e["size"]
    items = sorted(total.items(), key=lambda kv: -kv[1][0])
    s = sum(v[0] for _, v in items) or 1
    head = [(n, c[0] / s, c[1]) for n, c in items[:top]]
    rest = 1 - sum(p for _, p, _ in head)
    if rest > 0.005:
        head.append(("Other", rest, "#4b4470"))
    return head


LANG_FILLS = [ACID, PINK, LILAC, PAPER, "#9B6BFF", DEEP]


def level(n, q):
    """Halftone dot (radius, fill, opacity) for a day's contribution count."""
    if n == 0:
        return 1.7, LILAC, 0.35
    if n <= q[0]:
        return 3.0, LILAC, 0.9
    if n <= q[1]:
        return 4.1, PAPER, 0.95
    if n <= q[2]:
        return 5.0, PAPER, 1
    return 6.0, ACID, 1


def render(v):
    cc = v["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    cur, longest = streaks(days)
    best = max(days, key=lambda d: d["contributionCount"])
    active = sorted(d["contributionCount"] for d in days if d["contributionCount"])
    q = [active[int(len(active) * f)] for f in (0.25, 0.5, 0.8)] if active else [1, 2, 3]
    langs = languages(v)
    since = v["createdAt"][:4]
    updated = dt.date.fromisoformat(days[-1]["date"]).strftime("%d %b %Y").upper()
    best_date = dt.date.fromisoformat(best["date"]).strftime("%d %b").upper()
    total = f'{cal["totalContributions"]:,}'

    o = []
    a = o.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
      f'aria-label="{total} contributions in the last 12 months">')
    a(f'''<defs><style>{fonts_css("Bowlby")}{BASE_CSS}{STICKER_CSS}
  .m {{ font-family: {MONO}; font-weight: 700; letter-spacing: 1.4px; }}
  .col {{ animation: dotIn .5s cubic-bezier(.3,1.5,.5,1) both; transform-box: fill-box; transform-origin: center; }}
  @keyframes dotIn {{ from {{ opacity: 0; transform: scale(.2); }} to {{ opacity: 1; transform: none; }} }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  .grow {{ transform-box: fill-box; transform-origin: left; animation: grow 1.1s .4s cubic-bezier(.2,.8,.2,1) both; }}
</style>
{halftone_defs("ht", LILAC, 10, 3.2)}
<radialGradient id="fadeG" cx="1000" cy="0" r="520" gradientUnits="userSpaceOnUse">
  <stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  <animate attributeName="cx" values="1000;700;1000" dur="16s" repeatCount="indefinite"/></radialGradient>
<mask id="fade"><rect width="{W}" height="{H}" fill="url(#fadeG)"/></mask>
<clipPath id="card"><rect width="{CARD_W}" height="{CARD_H}" rx="22"/></clipPath>
<clipPath id="bar"><rect x="440" y="268" width="716" height="30" rx="15"/></clipPath>
</defs>''')
    # card body
    a(f'<rect x="{SHADOW}" y="{SHADOW}" width="{CARD_W}" height="{CARD_H}" rx="22" fill="{INK}"/>')
    a(f'<g clip-path="url(#card)"><rect width="{CARD_W}" height="{CARD_H}" fill="{VIOLET}"/>'
      f'<rect width="{CARD_W}" height="{CARD_H}" fill="url(#ht)" opacity=".4" mask="url(#fade)"/></g>')

    # masthead
    a(f'<text class="m" x="34" y="40" font-size="13" fill="{PAPER}">ACTIVITY REPORT — LAST 12 MONTHS</text>')
    a(f'<text class="m" x="{CARD_W - 34}" y="40" font-size="13" fill="{PAPER}" text-anchor="end">UPDATED {updated}</text>')
    a(f'<rect x="34" y="52" width="{CARD_W - 68}" height="2" fill="{PAPER}" opacity=".55"/>')

    # headline number, printed like the banner's sticker type
    a('<g class="slap" style="animation-delay:.1s">')
    for dx, dy, fill, stroke, sw in ((6, 7, INK, INK, 16), (0, 0, PAPER, PAPER, 16), (0, 0, ACID, INK, 3)):
        a(f'<text x="{34 + dx}" y="{146 + dy}" font-family="Bowlby" font-size="84" fill="{fill}" stroke="{stroke}" '
          f'stroke-width="{sw}" stroke-linejoin="round">{total}</text>')
    a('</g>')
    a(f'<text class="m" x="36" y="190" font-size="13" fill="{PAPER}">CONTRIBUTIONS · {cc["restrictedContributionsCount"]:,} PRIVATE</text>')

    # stat stickers
    tiles = [(str(cur), "DAY STREAK NOW", PAPER), (str(longest), "LONGEST STREAK", ACID),
             (str(best["contributionCount"]), f"BEST DAY · {best_date}", LILAC), (since, "ON GITHUB SINCE", PINK)]
    for i, (num, lab, fill) in enumerate(tiles):
        x, y = 34 + (i % 2) * 186, 214 + (i // 2) * 84
        rot = (-2, 1.6, 1.2, -1.8)[i]
        a(f'<g class="slap" style="animation-delay:{.3 + i * .09:.2f}s"><g transform="rotate({rot} {x + 85} {y + 35})">'
          f'<rect x="{x + 5}" y="{y + 6}" width="170" height="70" rx="12" fill="{INK}"/>'
          f'<rect x="{x}" y="{y}" width="170" height="70" rx="12" fill="{fill}" stroke="{INK}" stroke-width="3"/>'
          f'<text x="{x + 16}" y="{y + 38}" font-family="Bowlby" font-size="28" fill="{INK}">{num}</text>'
          f'<text class="m" x="{x + 16}" y="{y + 58}" font-size="10.5" fill="{DEEP}">{lab}</text></g></g>')

    # contribution map as a halftone screen: bigger dot, busier day
    gx, gy, pitch = 446, 104, 13.5
    a(f'<text class="m" x="440" y="88" font-size="12" fill="{ACID}">CONTRIBUTION MAP</text>')
    best_xy = None
    for wi, w in enumerate(weeks):
        a(f'<g class="col" style="animation-delay:{wi * 0.02:.2f}s">')
        for d in w["contributionDays"]:
            wd = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            r, fill, op = level(d["contributionCount"], q)
            cx, cy = gx + wi * pitch, gy + wd * pitch
            if d is best:
                best_xy = (cx, cy)
            stroke = f' stroke="{INK}" stroke-width="1.5"' if fill == ACID else ""
            a(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" fill-opacity="{op}"{stroke}/>')
        a('</g>')
    if best_xy:
        a(sparkle(best_xy[0], best_xy[1], 11, PINK, delay=1.2, sw=2))
    ly = gy + 7 * pitch + 6
    lx = 1156 - 5 * 15 - 44
    a(f'<text class="m" x="{lx - 10}" y="{ly + 4}" font-size="10.5" fill="{PAPER}" text-anchor="end">LESS</text>')
    for i, n in enumerate((0, q[0], q[1], q[2], q[2] + 1)):
        r, fill, op = level(n, q)
        a(f'<circle cx="{lx + i * 15}" cy="{ly}" r="{r}" fill="{fill}" fill-opacity="{op}"/>')
    a(f'<text class="m" x="{lx + 5 * 15 - 2}" y="{ly + 4}" font-size="10.5" fill="{PAPER}">MORE</text>')

    # languages: chunky outlined bar + legend pills
    a(f'<text class="m" x="440" y="254" font-size="12" fill="{ACID}">LANGUAGES</text>')
    a(f'<rect x="445" y="274" width="716" height="30" rx="15" fill="{INK}"/>')
    a('<g clip-path="url(#bar)"><g class="grow">')
    x = 440
    for i, (name, p, _) in enumerate(langs):
        w = 716 * p
        a(f'<rect x="{x:.1f}" y="268" width="{w + 1:.1f}" height="30" fill="{LANG_FILLS[i % len(LANG_FILLS)]}"/>')
        if x > 440:
            a(f'<rect x="{x - 1.5:.1f}" y="268" width="3" height="30" fill="{INK}"/>')
        x += w
    a('</g></g>')
    a(f'<rect x="440" y="268" width="716" height="30" rx="15" fill="none" stroke="{INK}" stroke-width="3"/>')
    x = 440
    for i, (name, p, _) in enumerate(langs):
        txt = f"{name.upper()} {p * 100:.0f}%" if p >= 0.01 else f"{name.upper()} &lt;1%"
        w = len(txt.replace("&lt;", "<")) * 8.4 + 40
        a(f'<g class="slap" style="animation-delay:{.9 + i * .07:.2f}s"><rect x="{x}" y="318" width="{w:.0f}" height="30" rx="15" '
          f'fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
          f'<circle cx="{x + 16}" cy="333" r="6.5" fill="{LANG_FILLS[i % len(LANG_FILLS)]}" stroke="{INK}" stroke-width="2"/>'
          f'<text class="m" x="{x + 29}" y="338" font-size="12.5" fill="{INK}" letter-spacing=".6">{txt}</text></g>')
        x += w + 10

    a(f'<rect x="1.5" y="1.5" width="{CARD_W - 3}" height="{CARD_H - 3}" rx="21" fill="none" stroke="{INK}" stroke-width="3"/>')
    a('</svg>')
    return "\n".join(o)


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(render(fetch()))
    print(OUT.relative_to(ROOT))
