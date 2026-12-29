#!/usr/bin/env python3
"""Generate self-hosted glassmorphism SVG cards for the profile README.

Usage: GITHUB_TOKEN=... python3 scripts/generate_cards.py
No third-party dependencies.
"""
import datetime
import json
import os
import urllib.request

USER = "devcodex07x"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""

MONO = "'JetBrains Mono','Fira Code',Consolas,monospace"
SANS = "'Segoe UI','Inter',Arial,sans-serif"

PALETTE = ["#22d3ee", "#8b5cf6", "#f472b6", "#34d399", "#fbbf24", "#60a5fa", "#f97316"]
LANG_COLORS = {
    "Dart": "#0175C2", "Python": "#3776AB", "JavaScript": "#F7DF1E", "TypeScript": "#3178C6",
    "CSS": "#1572B6", "HTML": "#E34F26", "Kotlin": "#7F52FF", "Java": "#ED8B00",
    "PHP": "#777BB4", "Shell": "#4EAA25", "C++": "#00599C", "C#": "#239120",
}
IGNORE_LANGS = {"Procfile", "Dockerfile"}

STACK = [
    ("TypeScript", "#3178C6"), ("JavaScript", "#F7DF1E"), ("React", "#61DAFB"),
    ("Next.js", "#E2E8F0"), ("Node.js", "#5FA04E"), ("Python", "#3776AB"),
    ("Java", "#ED8B00"), ("Kotlin", "#7F52FF"), ("Dart", "#0175C2"),
    ("HTML5", "#E34F26"), ("CSS3", "#1572B6"), ("Tailwind", "#06B6D4"),
    ("PHP", "#777BB4"), ("MySQL", "#4479A1"), ("PostgreSQL", "#4169E1"),
    ("Firebase", "#FFCA28"), ("Git", "#F05032"), ("GitHub", "#E2E8F0"),
    ("Linux", "#FCC624"), ("Docker", "#2496ED"), ("Android", "#34A853"),
    ("AI / LLM", "#A78BFA"),
]


def api(path, graphql=None):
    data = None
    headers = {"User-Agent": "devcodex07x-profile-cards", "Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    if graphql is not None:
        url = "https://api.github.com/graphql"
        data = json.dumps({"query": graphql}).encode()
        headers["Content-Type"] = "application/json"
    else:
        url = "https://api.github.com" + path
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fetch_data():
    user = api("/users/" + USER)
    repos = api("/users/%s/repos?per_page=100&type=owner" % USER)
    public_repos = [r for r in repos if not r.get("fork") and not r.get("private")]
    langs = {}
    for r in public_repos:
        try:
            for k, v in api("/repos/%s/%s/languages" % (USER, r["name"])).items():
                if k not in IGNORE_LANGS:
                    langs[k] = langs.get(k, 0) + v
        except Exception:
            pass
    cal = None
    try:
        q = ('query { user(login: "%s") { contributionsCollection { contributionCalendar '
             '{ totalContributions weeks { contributionDays { date contributionCount } } } } } }' % USER)
        d = api(None, graphql=q)
        cal = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    except Exception as e:
        print("contributions fetch failed:", e)
    return user, public_repos, langs, cal


def svg_open(w, h, extra_defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#05070f"/><stop offset="0.5" stop-color="#080d1c"/><stop offset="1" stop-color="#0d0a1f"/>
    </linearGradient>
    <radialGradient id="g1" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#22d3ee" stop-opacity="0.35"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g2" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#8b5cf6" stop-opacity="0.4"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.10"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.025"/>
    </linearGradient>
    <linearGradient id="border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.40"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.07"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.22"/>
    </linearGradient>
    <linearGradient id="grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#a5f3fc"/><stop offset="0.5" stop-color="#c4b5fd"/><stop offset="1" stop-color="#f9a8d4"/>
    </linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="50"/></filter>
    <clipPath id="clip"><rect width="{w}" height="{h}" rx="28"/></clipPath>
    {extra_defs}
  </defs>
  <g clip-path="url(#clip)">
    <rect width="{w}" height="{h}" fill="url(#bg)"/>
    <circle cx="140" cy="30" r="190" fill="url(#g1)" filter="url(#blur)"/>
    <circle cx="{w-140}" cy="{h-20}" r="200" fill="url(#g2)" filter="url(#blur)"/>
'''


def svg_close(w, h):
    return f'<rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="28" stroke="url(#border)" stroke-width="1.5"/>\n  </g>\n</svg>\n'


def gen_stats(user, repos, langs, total_contrib):
    w, h = 1280, 372
    s = svg_open(w, h)
    s += f'<text x="62" y="54" font-family="{MONO}" font-size="13" fill="#a5f3fc" letter-spacing="3">◈ GITHUB UNIVERSE</text>\n'
    s += f'<path d="M62 68H1218" stroke="#ffffff" stroke-opacity="0.1"/>\n'
    s += f'<text x="1218" y="54" text-anchor="end" font-family="{MONO}" font-size="12" fill="#64748b">live data · auto-updated</text>\n'

    metrics = [
        ("PUBLIC REPOS", str(user.get("public_repos", len(repos))), "#a5f3fc"),
        ("CONTRIBUTIONS", str(total_contrib if total_contrib is not None else "—"), "#c4b5fd"),
        ("FOLLOWERS", str(user.get("followers", 0)), "#f9a8d4"),
        ("LANGUAGES", str(len(langs)), "#86efac"),
    ]
    for i, (label, value, color) in enumerate(metrics):
        x = 62 + (i % 2) * 274
        y = 92 + (i // 2) * 120
        s += f'<rect x="{x}" y="{y}" width="258" height="104" rx="18" fill="url(#glass)" stroke="url(#border)" stroke-width="1.2"/>\n'
        s += f'<rect x="{x+22}" y="{y+22}" width="4" height="58" rx="2" fill="{color}"/>\n'
        s += f'<text x="{x+42}" y="{y+66}" font-family="{SANS}" font-weight="800" font-size="38" fill="{color}">{esc(value)}</text>\n'
        s += f'<text x="{x+42}" y="{y+88}" font-family="{MONO}" font-size="11" fill="#94a3b8" letter-spacing="1.6">{label}</text>\n'

    # languages panel
    px, py, pw, ph = 632, 92, 586, 224
    s += f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="18" fill="url(#glass)" stroke="url(#border)" stroke-width="1.2"/>\n'
    s += f'<text x="{px+26}" y="{py+34}" font-family="{MONO}" font-size="12" fill="#a5f3fc" letter-spacing="2">TOP LANGUAGES</text>\n'
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)[:5]
    for i, (name, val) in enumerate(top):
        pct = val * 100.0 / total
        y = py + 62 + i * 31
        col = LANG_COLORS.get(name, PALETTE[i % len(PALETTE)])
        s += f'<text x="{px+26}" y="{y+10}" font-family="{SANS}" font-weight="600" font-size="13" fill="#e2e8f0">{esc(name)}</text>\n'
        s += f'<text x="{px+pw-26}" y="{y+10}" text-anchor="end" font-family="{MONO}" font-size="12" fill="#94a3b8">{pct:.1f}%</text>\n'
        s += f'<rect x="{px+116}" y="{y-2}" width="360" height="10" rx="5" fill="#ffffff" fill-opacity="0.08"/>\n'
        s += f'<rect x="{px+116}" y="{y-2}" width="{max(8, 360*pct/100):.1f}" height="10" rx="5" fill="{col}"/>\n'
    if not top:
        s += f'<text x="{px+26}" y="{py+100}" font-family="{SANS}" font-size="14" fill="#64748b">No public language data yet.</text>\n'
    s += svg_close(w, h)
    return s


def gen_contributions(cal):
    w, h = 1280, 376
    s = svg_open(w, h)
    total = cal["totalContributions"] if cal else 0
    s += f'<text x="62" y="54" font-family="{MONO}" font-size="13" fill="#a5f3fc" letter-spacing="3">◈ CONTRIBUTION GRAPH</text>\n'
    s += f'<path d="M62 68H1218" stroke="#ffffff" stroke-opacity="0.1"/>\n'
    s += f'<text x="1218" y="54" text-anchor="end" font-family="{MONO}" font-size="12.5" fill="#c4b5fd">{total} contributions in the last year</text>\n'
    s += f'<rect x="62" y="86" width="1156" height="250" rx="20" fill="url(#glass)" stroke="url(#border)" stroke-width="1.2"/>\n'
    if not cal:
        s += f'<text x="640" y="220" text-anchor="middle" font-family="{SANS}" font-size="15" fill="#94a3b8">Contribution data unavailable right now.</text>\n'
        return s + svg_close(w, h)

    weeks = cal["weeks"]
    cell, gap = 15, 5
    step = cell + gap
    grid_w = len(weeks) * step - gap
    x0 = int(62 + (1156 - grid_w) / 2)
    y0 = 150
    colors = ["#ffffff", "#0e7490", "#0891b2", "#8b5cf6", "#f472b6"]
    opac = ["0.055", "0.9", "1", "1", "1"]

    # month labels
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    last_m = None
    last_label_x = -999
    for wi, week in enumerate(weeks):
        days = week["contributionDays"]
        if not days:
            continue
        try:
            d = datetime.date.fromisoformat(days[0]["date"])
        except Exception:
            continue
        m = d.month
        if m != last_m:
            x = x0 + wi * step
            if x < x0 + grid_w - 30 and x - last_label_x >= 44:
                s += f'<text x="{x}" y="{y0-14}" font-family="{MONO}" font-size="11" fill="#64748b">{months[m-1]}</text>\n'
                last_label_x = x
            last_m = m
        for di, day in enumerate(days):
            c = day["contributionCount"]
            lvl = 0 if c == 0 else (1 if c <= 2 else (2 if c <= 5 else (3 if c <= 9 else 4)))
            x = x0 + wi * step
            y = y0 + di * step
            s += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="4" fill="{colors[lvl]}" fill-opacity="{opac[lvl]}"/>\n'

    # weekday labels
    for di, label in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        s += f'<text x="{x0-12}" y="{y0 + di*step + 12}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="#64748b">{label}</text>\n'

    # legend
    lx = x0 + grid_w - 190
    ly = 302
    s += f'<text x="{lx}" y="{ly+12}" font-family="{MONO}" font-size="11" fill="#64748b">Less</text>\n'
    for i in range(5):
        s += f'<rect x="{lx+42+i*20}" y="{ly}" width="14" height="14" rx="4" fill="{colors[i]}" fill-opacity="{opac[i]}"/>\n'
    s += f'<text x="{lx+150}" y="{ly+12}" font-family="{MONO}" font-size="11" fill="#64748b">More</text>\n'
    s += svg_close(w, h)
    return s


def gen_stack():
    w = 1280
    max_w = 1156
    rows, cur, cur_w = [], [], 0
    fs = 13.5
    for name, color in STACK:
        tw = len(name) * 8.6
        pw = int(tw + 58)
        if cur and cur_w + pw > max_w:
            rows.append((cur, cur_w))
            cur, cur_w = [], 0
        cur.append((name, color, pw))
        cur_w += pw + 12
    if cur:
        rows.append((cur, cur_w))
    top, ph, gap = 88, 44, 12
    h = top + len(rows) * (ph + gap) + 18
    s = svg_open(w, h)
    s += f'<text x="62" y="54" font-family="{MONO}" font-size="13" fill="#a5f3fc" letter-spacing="3">◈ TECH ARSENAL</text>\n'
    s += f'<path d="M62 68H1218" stroke="#ffffff" stroke-opacity="0.1"/>\n'
    for ri, (row, rw) in enumerate(rows):
        x = 62
        y = top + ri * (ph + gap)
        for name, color, pw in row:
            s += f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" rx="13" fill="url(#glass)" stroke="url(#border)" stroke-width="1.2"/>\n'
            s += f'<circle cx="{x+22}" cy="{y+ph/2}" r="5" fill="{color}"/>\n'
            s += f'<text x="{x+38}" y="{y+28}" font-family="{MONO}" font-size="{fs}" font-weight="600" fill="#e2e8f0">{esc(name)}</text>\n'
            x += pw + 12
    s += svg_close(w, h)
    return s


def write(name, content):
    os.makedirs(ASSETS, exist_ok=True)
    path = os.path.join(ASSETS, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", path)


def main():
    user, repos, langs, cal = fetch_data()
    total_contrib = cal["totalContributions"] if cal else None
    write("stats.svg", gen_stats(user, repos, langs, total_contrib))
    if cal:
        write("contributions.svg", gen_contributions(cal))
    else:
        print("keeping existing contributions.svg (no calendar data)")
    write("stack.svg", gen_stack())


if __name__ == "__main__":
    main()
