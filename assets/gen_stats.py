"""Generate the GitHub activity card (metrics/github-stats.svg) for the profile README.

Usage:  GITHUB_TOKEN=... python3 assets/gen_stats.py
Locally it falls back to `gh auth token`. In CI it runs daily from
.github/workflows/metrics.yml with the METRICS_TOKEN secret.

Privacy: only aggregate numbers and language names are drawn. No repository,
organisation or project names ever end up in the image.
"""
import datetime as dt, json, os, pathlib, subprocess, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "metrics" / "github-stats.svg"
W, H = 1200, 400
FONT = '"Segoe UI", -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif'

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


def level_colour(n, q):
    if n == 0:
        return "#ffffff", 0.06
    if n <= q[0]:
        return "#4b2fb0", 0.9
    if n <= q[1]:
        return "#7c5cff", 0.95
    if n <= q[2]:
        return "#b48cff", 1
    return "#5ee7ff", 1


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
    updated = dt.date.fromisoformat(days[-1]["date"]).strftime("%d %b %Y")
    best_date = dt.date.fromisoformat(best["date"]).strftime("%d %b")

    o = []
    a = o.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
      f'aria-label="{cal["totalContributions"]} contributions in the last year">')
    a(f'''<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#07051a"/><stop offset="1" stop-color="#1c0f4a"/></linearGradient>
  <linearGradient id="num" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#b48cff"/></linearGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5ee7ff" stop-opacity="0"/><stop offset="0.5" stop-color="#5ee7ff" stop-opacity="0.35"/><stop offset="1" stop-color="#5ee7ff" stop-opacity="0"/></linearGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#9f8bff" fill-opacity="0.15"/></pattern>
  <clipPath id="grid"><rect x="420" y="70" width="745" height="100"/></clipPath>
</defs>
<style>
  .t {{ font-family: {FONT}; }}
  .k {{ font-size: 13px; font-weight: 700; fill: #9f8bff; letter-spacing: 2.5px; }}
  .big {{ font-size: 58px; font-weight: 800; }}
  .n {{ font-size: 30px; font-weight: 800; fill: #fff; }}
  .l {{ font-size: 14px; fill: #b9b0e6; }}
  .col {{ animation: pop .6s ease-out both; }}
  @keyframes pop {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: none; }} }}
  .fade {{ animation: pop 1s ease-out both; }}
  @media (prefers-reduced-motion: reduce) {{ .col, .fade {{ animation: none; }} }}
</style>''')
    a(f'<rect width="{W}" height="{H}" rx="22" fill="url(#bg)"/><rect width="{W}" height="{H}" rx="22" fill="url(#dots)"/>')

    # ---- headline numbers (left) ----
    a('<g class="t fade">')
    a(f'<text class="k" x="40" y="58">LAST 12 MONTHS</text>')
    a(f'<text class="big" x="38" y="124" fill="url(#num)" filter="url(#glow)">{cal["totalContributions"]:,}</text>')
    a(f'<text class="l" x="40" y="150">contributions, {cc["restrictedContributionsCount"]:,} of them private</text>')
    tiles = [(f"{cur}", "day streak now"), (f"{longest}", "longest streak"),
             (f"{best['contributionCount']}", f"best day · {best_date}"), (since, "on GitHub since")]
    for i, (num, lab) in enumerate(tiles):
        x, y = 40 + (i % 2) * 180, 200 + (i // 2) * 76
        a(f'<rect x="{x}" y="{y}" width="166" height="62" rx="12" fill="#ffffff" fill-opacity="0.05" stroke="#736ec3" stroke-opacity="0.4"/>')
        a(f'<text class="n" x="{x + 14}" y="{y + 34}">{num}</text>')
        a(f'<text class="l" x="{x + 14}" y="{y + 52}" font-size="12">{lab}</text>')
    a('</g>')

    # ---- contribution heatmap (right) ----
    a(f'<text class="t k" x="420" y="58">CONTRIBUTION MAP</text>')
    a(f'<text class="t l" x="1165" y="58" text-anchor="end" font-size="12">updated {updated}</text>')
    gx, gy, cell, gap = 420, 70, 11, 3
    for wi, w in enumerate(weeks):
        a(f'<g class="col" style="animation-delay:{wi * 0.018:.3f}s">')
        for d in w["contributionDays"]:
            wd = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            col, op = level_colour(d["contributionCount"], q)
            glow = ' filter="url(#glow)"' if col == "#5ee7ff" else ""
            a(f'<rect x="{gx + wi * (cell + gap)}" y="{gy + wd * (cell + gap)}" width="{cell}" height="{cell}" rx="2.5" '
              f'fill="{col}" fill-opacity="{op}"{glow}/>')
        a('</g>')
    a(f'<g clip-path="url(#grid)"><rect x="300" y="70" width="90" height="100" fill="url(#beam)">'
      f'<animate attributeName="x" values="300;1180" dur="4.5s" repeatCount="indefinite"/></rect></g>')
    # legend
    lx = 1165 - 5 * 15 - 64
    a(f'<text class="t l" x="{lx - 8}" y="{gy + 7 * (cell + gap) + 16}" text-anchor="end" font-size="12">less</text>')
    for i, c in enumerate(["#ffffff", "#4b2fb0", "#7c5cff", "#b48cff", "#5ee7ff"]):
        a(f'<rect x="{lx + i * 15}" y="{gy + 7 * (cell + gap) + 6}" width="11" height="11" rx="2.5" fill="{c}" fill-opacity="{0.06 if i == 0 else 1}"/>')
    a(f'<text class="t l" x="{lx + 5 * 15 + 4}" y="{gy + 7 * (cell + gap) + 16}" font-size="12">more</text>')

    # ---- languages (right, bottom) ----
    by = 236
    a(f'<text class="t k" x="420" y="{by}">LANGUAGES</text>')
    bx, bw = 420, 745
    a(f'<clipPath id="bar"><rect x="{bx}" y="{by + 16}" width="{bw}" height="14" rx="7"/></clipPath><g clip-path="url(#bar)">')
    x = bx
    for name, p, c in langs:
        w = bw * p
        a(f'<rect x="{x:.1f}" y="{by + 16}" width="{w + 1:.1f}" height="14" fill="{c}"/>')
        x += w
    a(f'<rect x="{bx - 120}" y="{by + 16}" width="120" height="14" fill="url(#beam)">'
      f'<animate attributeName="x" values="{bx - 120};{bx + bw}" dur="3.5s" repeatCount="indefinite"/></rect></g>')
    for i, (name, p, c) in enumerate(langs):
        lx, ly = bx + (i % 3) * 250, by + 62 + (i // 3) * 30
        a(f'<circle cx="{lx + 6}" cy="{ly - 5}" r="6" fill="{c}"/>')
        a(f'<text class="t l" x="{lx + 20}" y="{ly}"><tspan fill="#fff" font-weight="700">{name}</tspan>  {p * 100:.1f}%</text>')

    a(f'<rect width="{W}" height="{H}" rx="22" fill="none" stroke="#736ec3" stroke-opacity="0.45" stroke-width="2"/>')
    a('</svg>')
    return "\n".join(o)


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(render(fetch()))
    print(OUT.relative_to(ROOT))
