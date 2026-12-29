#!/usr/bin/env python3
"""Generate assets/live-build.svg — multiplayer cursor realtime UI build animation."""
import os

T = 16.0
W, H = 1280, 720
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "live-build.svg")
MONO = "'JetBrains Mono','Fira Code',Consolas,monospace"
SANS = "'Segoe UI','Inter',Arial,sans-serif"


def kf(points, attr="opacity", tag="animate", extra=""):
    pts = list(points)
    if pts[0][0] > 0:
        pts.insert(0, (0, pts[0][1]))
    if pts[-1][0] < T:
        pts.append((T, pts[-1][1]))
    kt = ";".join("%.5f" % (t / T) for t, _ in pts)
    vals = ";".join(str(v) for _, v in pts)
    return ('<%s attributeName="%s" values="%s" keyTimes="%s" dur="%ss" '
            'repeatCount="indefinite" %s/>' % (tag, attr, vals, kt, T, extra))


def show(t_in, t_out, d_in=0.25, d_out=0.25):
    """Opacity: hidden at 0, fade in at t_in, visible, fade out at t_out, hidden to T."""
    return kf([(0, 0), (t_in, 0), (t_in + d_in, 1), (t_out, 1), (t_out + d_out, 0), (T, 0)])


def pop_y(t_in, dy=16, d=0.35):
    pts = [(0, f"0 {dy}"), (t_in, f"0 {dy}"), (t_in + d, "0 0"), (T, "0 0")]
    kt = ";".join("%.5f" % (t / T) for t, _ in pts)
    vals = ";".join(v for _, v in pts)
    return ('<animateTransform attributeName="transform" type="translate" values="%s" '
            'keyTimes="%s" dur="%ss" repeatCount="indefinite"/>' % (vals, kt, T))


def cursor(name, color, pts, tcol="#041018"):
    kt = ";".join("%.5f" % (t / T) for t, _, _ in pts)
    vals = ";".join("%s %s" % (x, y) for _, x, y in pts)
    splines = ";".join(["0.35 0 0.25 1"] * (len(pts) - 1))
    lw = int(len(name) * 8.2 + 20)
    return f'''<g>
      <animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kt}" keySplines="{splines}" calcMode="spline" dur="{T}s" repeatCount="indefinite"/>
      <path d="M0 0 L0 19 L5.2 14.6 L8.6 22.8 L11.8 21.4 L8.4 13.2 L15 13.2 Z" fill="{color}" stroke="#ffffff" stroke-width="1.5" stroke-linejoin="round"/>
      <rect x="14" y="20" width="{lw}" height="24" rx="8" fill="{color}"/>
      <text x="{14 + lw / 2:.1f}" y="36.5" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="12.5" fill="{tcol}">{name}</text>
    </g>'''


def ripple(x, y, color, t, r=10):
    return f'''<circle cx="{x}" cy="{y}" r="{r}" stroke="{color}" stroke-width="2.5" fill="{color}" fill-opacity="0.15">
      <animate attributeName="opacity" values="0;0;0.95;0;0" keyTimes="0;{max(0, t - 0.02) / T:.5f};{t / T:.5f};{(t + 0.5) / T:.5f};1" dur="{T}s" repeatCount="indefinite"/>
      <animate attributeName="r" values="6;6;30;30" keyTimes="0;{max(0, t) / T:.5f};{min(T, t + 0.5) / T:.5f};1" dur="{T}s" repeatCount="indefinite"/>
    </circle>'''


def build():
    s = []
    a = s.append
    a(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" fill="none">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="{W}" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#05070f"/><stop offset="0.5" stop-color="#080d1c"/><stop offset="1" stop-color="#0d0a1f"/>
    </linearGradient>
    <radialGradient id="g1" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#22d3ee" stop-opacity="0.30"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g2" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#8b5cf6" stop-opacity="0.38"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g3" cx="0.5" cy="0.5" r="0.5">
      <stop offset="0" stop-color="#f472b6" stop-opacity="0.28"/><stop offset="1" stop-color="#f472b6" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.10"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.025"/>
    </linearGradient>
    <linearGradient id="border" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.42"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.08"/><stop offset="1" stop-color="#ffffff" stop-opacity="0.24"/>
    </linearGradient>
    <linearGradient id="nameGrad" x1="280" y1="130" x2="720" y2="190" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#ffffff"/><stop offset="0.5" stop-color="#a5f3fc"/><stop offset="1" stop-color="#c4b5fd"/>
    </linearGradient>
    <linearGradient id="liveGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#8b5cf6"/>
    </linearGradient>
    <linearGradient id="barGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#a5f3fc"/><stop offset="0.5" stop-color="#c4b5fd"/><stop offset="1" stop-color="#f9a8d4"/>
    </linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="55"/></filter>
    <filter id="glow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="9" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.2" fill="#ffffff" fill-opacity="0.09"/>
    </pattern>
    <clipPath id="frameClip"><rect width="{W}" height="{H}" rx="28"/></clipPath>
    <clipPath id="revealName"><rect x="278" y="118" width="0" height="86">
      {kf([(0, 0), (3.0, 0), (4.35, 380), (T, 380)], attr="width")}
    </rect></clipPath>
    <clipPath id="revealSub"><rect x="280" y="204" width="0" height="30">
      {kf([(0, 0), (4.45, 0), (5.25, 244), (T, 244)], attr="width")}
    </rect></clipPath>
  </defs>

  <g clip-path="url(#frameClip)">
    <rect width="{W}" height="{H}" fill="url(#bg)"/>
    <circle cx="160" cy="80" r="230" fill="url(#g1)" filter="url(#blur)"/>
    <circle cx="1130" cy="220" r="260" fill="url(#g2)" filter="url(#blur)"/>
    <circle cx="520" cy="660" r="230" fill="url(#g3)" filter="url(#blur)"/>
    <rect y="44" width="{W}" height="{H - 44}" fill="url(#dots)"/>

    <!-- editor top bar -->
    <rect width="{W}" height="44" fill="#070b16" fill-opacity="0.9"/>
    <path d="M0 44H{W}" stroke="#ffffff" stroke-opacity="0.09"/>
    <circle cx="26" cy="22" r="5.5" fill="#ff5f57"/>
    <circle cx="44" cy="22" r="5.5" fill="#febc2e"/>
    <circle cx="62" cy="22" r="5.5" fill="#28c840"/>
    <text x="90" y="27" font-family="{MONO}" font-size="13" fill="#94a3b8">live-build.fig — realtime multiplayer canvas</text>
    <text x="700" y="27" font-family="{MONO}" font-size="12" fill="#22d3ee" letter-spacing="1.4">▸ AI AUTO-BUILD</text>
    <text x="880" y="27" font-family="{MONO}" font-size="12" fill="#64748b">100%</text>
    <rect x="930" y="13" width="150" height="20" rx="6" fill="#ffffff" fill-opacity="0.06"/>
    <rect x="932" y="15" width="100" height="16" rx="4" fill="url(#liveGrad)" fill-opacity="0.35"/>
    <circle cx="1096" cy="23" r="10" fill="#22d3ee" fill-opacity="0.9"/>
    <text x="1096" y="27" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="10" fill="#041018">M</text>
    <circle cx="1118" cy="23" r="10" fill="#a78bfa" fill-opacity="0.95"/>
    <text x="1118" y="27" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="10" fill="#100a1f">R</text>
    <circle cx="1140" cy="23" r="10" fill="#f472b6" fill-opacity="0.95"/>
    <text x="1140" y="27" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="10" fill="#200a15">N</text>
    <rect x="1162" y="11" width="92" height="24" rx="12" fill="#34d399" fill-opacity="0.15" stroke="#34d399" stroke-opacity="0.5"/>
    <circle cx="1178" cy="23" r="4" fill="#34d399">
      <animate attributeName="opacity" values="1;0.25;1" dur="1.3s" repeatCount="indefinite"/>
    </circle>
    <text x="1190" y="27" font-family="{MONO}" font-size="11" fill="#a7f3d0" letter-spacing="1.2">LIVE</text>
  </g>

  <!-- scrollbar thumb -->
  <rect x="1258" y="70" width="4" height="150" rx="2" fill="#ffffff" fill-opacity="0.07"/>
  <rect x="1258" y="70" width="4" height="54" rx="2" fill="#8b5cf6" fill-opacity="0.85">
    {kf([(0, 70), (10.6, 70), (11.7, 120), (12.9, 260), (13.55, 260), (13.56, 70), (T, 70)], attr="y")}
  </rect>

  <g>''')

    # scene content (scrolls up while deleting)
    a(f'''    <animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 -30;0 -230;0 -230;0 0;0 0" keyTimes="0;{10.8 / T:.5f};{11.6 / T:.5f};{12.8 / T:.5f};{(13.5) / T:.5f};{(13.51) / T:.5f};1" dur="{T}s" repeatCount="indefinite"/>''')

    # ---- main profile frame ----
    a(f'''    <g>
      <rect x="130" y="96" width="1020" height="322" rx="26" fill="url(#glass)" opacity="0">
        {kf([(0, 0), (2.3, 0), (2.9, 1), (11.4, 1), (11.7, 0), (T, 0)])}
      </rect>
      <rect x="130" y="96" width="1020" height="322" rx="26" stroke="url(#border)" stroke-width="2" stroke-dasharray="2684" stroke-dashoffset="2684">
        {kf([(0, 2684), (1.0, 2684), (3.0, 0), (T, 0)], attr="stroke-dashoffset")}
        {kf([(0, 1), (11.4, 1), (11.7, 0), (T, 0)])}
      </rect>
    </g>''')

    # ---- avatar ----
    a(f'''    <g opacity="0">
      {show(5.15, 10.95)}
      <circle cx="208" cy="190" r="46" stroke="#ffffff" stroke-opacity="0.12" stroke-width="7"/>
      <circle cx="208" cy="190" r="46" stroke="url(#liveGrad)" stroke-width="7" stroke-linecap="round" stroke-dasharray="289" stroke-dashoffset="289">
        {kf([(0, 289), (5.15, 289), (5.95, 0), (T, 0)], attr="stroke-dashoffset")}
      </circle>
      <circle cx="208" cy="190" r="38" fill="#0b1224"/>
      <text x="208" y="200" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="26" fill="#a5f3fc">DC</text>
    </g>''')

    # ---- name + subtitle (typewriter clip) ----
    a(f'''    <g>
      <g opacity="0">
        {kf([(0, 1), (10.9, 1), (11.15, 0), (T, 0)])}
        <g clip-path="url(#revealName)">
          <text x="280" y="180" font-family="{SANS}" font-weight="800" font-size="58" fill="url(#nameGrad)" letter-spacing="-1">DEV CODEX</text>
        </g>
        <rect x="280" y="128" width="4" height="52" rx="2" fill="#a5f3fc" opacity="0">
          {kf([(0, 0), (2.95, 0), (3.05, 1), (4.35, 1), (4.45, 0), (T, 0)])}
          {kf([(0, 280), (3.0, 280), (4.35, 666), (T, 666)], attr="x")}
        </rect>
      </g>
      <g opacity="0">
        {show(4.4, 11.0)}
        <g clip-path="url(#revealSub)">
          <text x="282" y="222" font-family="{MONO}" font-weight="700" font-size="15" fill="#67e8f9" letter-spacing="2.6">FULL STACK DEVELOPER</text>
        </g>
      </g>
      <rect x="282" y="238" width="0" height="7" rx="3.5" fill="#ffffff" fill-opacity="0.28">
        {kf([(0, 0), (5.5, 0), (6.1, 520), (10.95, 520), (11.15, 0), (T, 0)], attr="width")}
      </rect>
      <rect x="282" y="254" width="0" height="7" rx="3.5" fill="#ffffff" fill-opacity="0.18">
        {kf([(0, 0), (5.8, 0), (6.4, 420), (10.95, 420), (11.15, 0), (T, 0)], attr="width")}
      </rect>
    </g>''')

    # ---- chips ----
    chips = [("Web", "#22d3ee", 282, 122), ("Python", "#fbbf24", 412, 116), ("Android", "#34d399", 536, 128), ("AI", "#f472b6", 672, 84)]
    for i, (label, col, x, w) in enumerate(chips):
        t_in = 6.25 + i * 0.17
        a(f'''    <g opacity="0">
      {show(t_in, 10.95 + i * 0.04)}
      {pop_y(t_in, 12, 0.3)}
      <rect x="{x}" y="282" width="{w}" height="32" rx="10" fill="{col}" fill-opacity="0.12" stroke="{col}" stroke-opacity="0.45"/>
      <text x="{x + w / 2:.0f}" y="302.5" text-anchor="middle" font-family="{MONO}" font-size="12.5" fill="#e2e8f0">{label}</text>
    </g>''')

    # ---- live / publish button ----
    a(f'''    <g>
      <rect x="966" y="132" width="140" height="44" rx="22" fill="#8b5cf6" fill-opacity="0.3" filter="url(#glow)" opacity="0">
        {kf([(0, 0), (8.9, 0), (9.05, 0.95), (9.8, 0.35), (10.9, 0.35), (11.15, 0), (T, 0)])}
      </rect>
      <g opacity="0">
        {show(4.8, 10.9)}
        <rect x="966" y="132" width="140" height="44" rx="22" fill="url(#liveGrad)"/>
        <text x="1036" y="159" text-anchor="middle" font-family="{SANS}" font-weight="800" font-size="15" fill="#041018">Publish</text>
      </g>
    </g>''')

    # ---- project cards ----
    cards = [
        (130, "CODEX SOUND", "#22d3ee", 7.5, 11.65),
        (485, "DC BIND TOOL", "#f59e0b", 7.9, 11.95),
        (840, "LUDO NOVA", "#34d399", 8.3, 12.25),
    ]
    for x, title, col, t_in, t_out in cards:
        a(f'''    <g opacity="0">
      {show(t_in, t_out, 0.3, 0.28)}
      {pop_y(t_in, 22, 0.4)}
      <rect x="{x}" y="448" width="310" height="176" rx="20" fill="url(#glass)" stroke="url(#border)" stroke-width="1.5"/>
      <rect x="{x + 22}" y="470" width="44" height="44" rx="13" fill="{col}" fill-opacity="0.2" stroke="{col}" stroke-opacity="0.6"/>
      <circle cx="{x + 44}" cy="492" r="8" stroke="{col}" stroke-width="2.2"/>
      <text x="{x + 80}" y="492" font-family="{SANS}" font-weight="800" font-size="16" fill="#f8fafc">{title}</text>
      <text x="{x + 80}" y="510" font-family="{MONO}" font-size="10" fill="{col}" letter-spacing="1.2">FEATURED PROJECT</text>
      <rect x="{x + 22}" y="538" width="230" height="7" rx="3.5" fill="#ffffff" fill-opacity="0.24"/>
      <rect x="{x + 22}" y="554" width="180" height="7" rx="3.5" fill="#ffffff" fill-opacity="0.15"/>
      <rect x="{x + 22}" y="586" width="74" height="24" rx="8" fill="{col}" fill-opacity="0.14" stroke="{col}" stroke-opacity="0.4"/>
      <rect x="{x + 104}" y="586" width="58" height="24" rx="8" fill="#ffffff" fill-opacity="0.07" stroke="#ffffff" stroke-opacity="0.15"/>
    </g>''')

    # ---- selection box ----
    a(f'''    <g opacity="0">
      {kf([(0, 0), (9.75, 0), (10.0, 1), (10.9, 1), (11.15, 0), (T, 0)])}
      <rect x="118" y="84" width="1044" height="552" rx="22" stroke="#22d3ee" stroke-width="2" stroke-dasharray="10 8"/>
    </g>''')

    a('  </g>')  # end sceneContent

    # ---- delete key indicator pop (near top right) ----
    a(f'''  <g opacity="0">
    {kf([(0, 0), (10.7, 0), (10.85, 1), (11.4, 1), (11.55, 0), (T, 0)])}
    <rect x="1088" y="64" width="142" height="40" rx="12" fill="#ef4444" fill-opacity="0.9"/>
    <text x="1159" y="89" text-anchor="middle" font-family="{MONO}" font-weight="700" font-size="13" fill="#fff">⌫ Delete</text>
  </g>
  <g opacity="0">
    {kf([(0, 0), (8.85, 0), (9.0, 1), (9.55, 1), (9.7, 0), (T, 0)])}
    <rect x="966" y="190" width="160" height="30" rx="9" fill="#22d3ee" fill-opacity="0.15" stroke="#22d3ee" stroke-opacity="0.5"/>
    <text x="1046" y="210" text-anchor="middle" font-family="{MONO}" font-size="11.5" fill="#a5f3fc">✓ Published live</text>
  </g>''')

    # ---- click ripples ----
    clicks = [
        (700, 450, "#22d3ee", 7.5), (1050, 450, "#22d3ee", 7.9), (760, 450, "#22d3ee", 8.3),
        (1036, 154, "#a78bfa", 8.9),
        (208, 160, "#f472b6", 5.2), (121, 460, "#f472b6", 10.78),
        (310, 165, "#a78bfa", 3.05),
    ]
    for x, y, col, t in clicks:
        a('  ' + ripple(x, y, col, t))

    # ---- cursors ----
    maya = [
        (0.0, 250, 600), (0.7, 200, 300), (1.0, 130, 96), (1.9, 640, 96), (2.8, 1150, 96),
        (3.15, 1150, 418), (3.4, 980, 430), (5.0, 1180, 560), (7.3, 250, 468), (7.5, 250, 468),
        (7.9, 600, 468), (8.3, 950, 468), (8.8, 980, 560), (10.6, 1180, 640), (13.2, 1180, 640),
        (14.4, 900, 610), (15.6, 250, 600),
    ]
    rex = [
        (0.0, 430, 590), (2.85, 310, 160), (3.2, 360, 178), (4.35, 520, 176), (4.5, 320, 218),
        (5.25, 540, 222), (6.0, 760, 306), (7.35, 850, 390), (8.6, 1036, 168), (8.9, 1036, 168),
        (9.4, 1180, 250), (10.5, 1180, 250), (11.4, 1190, 520), (13.2, 1180, 640),
        (14.2, 800, 620), (15.6, 430, 590),
    ]
    nova = [
        (0.0, 720, 630), (5.0, 420, 300), (5.2, 208, 160), (5.9, 240, 220), (6.2, 340, 296),
        (6.5, 470, 300), (6.8, 610, 300), (7.0, 720, 330), (7.5, 960, 400), (9.8, 1120, 120),
        (10.3, 1195, 110), (10.75, 121, 470), (11.0, 190, 480), (11.5, 240, 500), (11.9, 560, 520),
        (12.3, 900, 520), (12.8, 1020, 580), (13.3, 1180, 640), (14.4, 1000, 620), (15.6, 720, 630),
    ]
    a('  ' + cursor("Maya", "#22d3ee", maya))
    a('  ' + cursor("Rex", "#a78bfa", rex))
    a('  ' + cursor("Nova", "#f472b6", nova))

    # frame border
    a(f'  <rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="28" stroke="url(#border)" stroke-width="1.5"/>\n</svg>\n')
    return "\n".join(s)


if __name__ == "__main__":
    svg = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", OUT, len(svg), "bytes")
