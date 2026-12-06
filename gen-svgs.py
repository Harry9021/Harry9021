"""Generates the Spider-Verse themed profile SVGs.  Usage: python gen-svgs.py
Edit the text below and re-run; fonts in assets/fonts are subset + embedded per SVG."""
import base64, io, math, os, random, re
from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "assets")
FONTS = os.path.join(OUT, "fonts")

BG, BG2 = "#050508", "#0d0b16"
RED, CRIM, BLUE = "#ff1f3d", "#9e0b20", "#2a5bff"
CYAN, PINK, YEL, BONE = "#22e4ff", "#ff2bd6", "#ffd60a", "#f3ede2"

CSS = """
.a{font-family:'An',Impact,'Arial Black',sans-serif}
.b{font-family:'Bg',Impact,'Arial Black',sans-serif}
.m{font-family:'JB',ui-monospace,Consolas,Menlo,monospace}
@keyframes fadeUp{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@keyframes flick{0%,100%{opacity:.85}48%{opacity:.85}50%{opacity:.1}53%{opacity:.85}}
@keyframes dash{to{stroke-dashoffset:-120}}
@keyframes jc{0%,86%,100%{transform:translate(-5px,0)}88%{transform:translate(-16px,3px)}91%{transform:translate(7px,-2px)}}
@keyframes jm{0%,86%,100%{transform:translate(5px,0)}88%{transform:translate(16px,-3px)}91%{transform:translate(-7px,2px)}}
@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}
.fu{animation:fadeUp .9s cubic-bezier(.2,.8,.2,1) both}
.fi{animation:fadeIn 1.2s ease both}
.win{animation:flick 7s steps(1) infinite}
.jc{animation:jc 4s steps(1) infinite}
.jm{animation:jm 4s steps(1) infinite}
.cur{animation:blink 1s steps(1) infinite}
.strand{stroke-dasharray:5 7;animation:dash 5s linear infinite}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

FONT_FILES = {".a": ("An", "anton.woff2"), ".b": ("Bg", "bangers.woff2"), ".m": ("JB", "jbmono.woff2")}


def font_faces(doc):
    chars = "".join(sorted(set(doc)))
    out = []
    for cls, (fam, fn) in FONT_FILES.items():
        if not re.search(r'class="([^"]* )?%s[ "]' % cls[1:], doc):
            continue
        opts = subset.Options()
        opts.flavor = "woff2"
        f = TTFont(os.path.join(FONTS, fn))
        s = subset.Subsetter(opts)
        s.populate(text=chars)
        s.subset(f)
        buf = io.BytesIO()
        f.flavor = "woff2"
        f.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        wt = "100 800" if fam == "JB" else "400"
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return "".join(out)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


COMMON_DEFS = (
    '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" stitchTiles="stitch"/>'
    '<feColorMatrix type="saturate" values="0"/></filter>'
    '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" fill-opacity=".35"/></pattern>'
    '<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient>'
    '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    f'<pattern id="dotR" width="7" height="7" patternUnits="userSpaceOnUse"><circle cx="3.5" cy="3.5" r="1.6" fill="{RED}"/></pattern>'
)


def svg(name, w, h, title, body, css="", defs="", overlay=True, frame=True):
    ov = ""
    if overlay:
        ov = (f'<rect width="{w}" height="{h}" fill="url(#vig)"/>'
              f'<rect width="{w}" height="{h}" fill="url(#scan)" opacity=".35"/>'
              f'<rect width="{w}" height="{h}" filter="url(#grain)" opacity=".07"/>')
    if frame:
        ov += hud(w, h)
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(title)}">'
           f'<title>{esc(title)}</title><defs><style>@@FONTS@@{CSS}{css}</style>{COMMON_DEFS}{defs}</defs>'
           f'<g>{body}</g>{ov}</svg>')
    doc = doc.replace("@@FONTS@@", font_faces(doc))
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"{name:20s} {len(doc)/1024:6.1f} KB")


def hud(w, h, c=RED, i=14, L=26):
    p = [f'<rect x="{i}" y="{i}" width="{w-2*i}" height="{h-2*i}" fill="none" stroke="{BONE}" stroke-opacity=".08"/>']
    for x, y, dx, dy in [(i, i, 1, 1), (w-i, i, -1, 1), (i, h-i, 1, -1), (w-i, h-i, -1, -1)]:
        p.append(f'<path d="M{x} {y+dy*L}V{y}H{x+dx*L}" fill="none" stroke="{c}" stroke-width="3"/>')
    return "".join(p)


def misprint(x, y, text, size, cls="a", fill=BONE, anchor="start", extra=""):
    t = f'x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" {extra}'
    return (f'<text class="{cls} jc" {t} fill="{CYAN}" fill-opacity=".8">{text}</text>'
            f'<text class="{cls} jm" {t} fill="{PINK}" fill-opacity=".8">{text}</text>'
            f'<text class="{cls}" {t} fill="{fill}">{text}</text>')


def web(cx, cy, a0, a1, rmax, rings=5, spokes=7, color="#fff", op=.3, sw=1.4):
    angs = [math.radians(a0 + (a1 - a0) * i / (spokes - 1)) for i in range(spokes)]
    out = [f'<g stroke="{color}" stroke-opacity="{op}" fill="none" stroke-width="{sw}">']
    for a in angs:
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+rmax*math.cos(a):.1f}" y2="{cy+rmax*math.sin(a):.1f}"/>')
    for k in range(1, rings + 1):
        r = rmax * (k / rings) ** 1.15
        pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in angs]
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            d += f" Q{mx+(cx-mx)*.14:.1f} {my+(cy-my)*.14:.1f} {x2:.1f} {y2:.1f}"
        out.append(f'<path d="{d}"/>')
    return "".join(out) + "</g>"


def spider(fill=RED, leg=None, s=1.0, eyes=True):
    leg = leg or fill
    legs = []
    for side in (-1, 1):
        for i, (kx, ky, fx, fy) in enumerate([(22, -18, 34, -36), (27, -4, 46, -14), (27, 10, 46, 22), (22, 22, 32, 46)]):
            legs.append(f'<path d="M{side*6} {8+i*4}Q{side*kx} {ky} {side*fx} {fy}" fill="none" stroke="{leg}" stroke-width="3.4" stroke-linecap="round"/>')
    e = ('<path d="M-8 2q4-6 7 1q-4 4-7-1zM8 2q-4-6-7 1q4 4 7-1z" fill="#fff"/>' if eyes else "")
    return (f'<g transform="scale({s})">{"".join(legs)}<ellipse cx="0" cy="34" rx="16" ry="21" fill="{fill}"/>'
            f'<ellipse cx="0" cy="8" rx="11" ry="11" fill="{fill}"/>{e}</g>')


def skyline(w, h, seed, maxh, x0=-10, x1=None, color="#07060c", win=.18):
    rnd = random.Random(seed)
    out, x = [], x0
    x1 = x1 or w
    while x < x1:
        bw = rnd.randint(36, 100)
        bh = rnd.randint(int(maxh(x) * .4), int(maxh(x)))
        y = h - bh
        out.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" fill="{color}"/>')
        if rnd.random() < .3:
            out.append(f'<rect x="{x+bw//2-2}" y="{y-30}" width="3" height="30" fill="{color}"/>'
                       f'<circle class="win" cx="{x+bw//2-.5}" cy="{y-31}" r="2.2" fill="{RED}" style="animation-delay:{rnd.uniform(0,7):.1f}s"/>')
        for wy in range(y + 12, h - 8, 16):
            for wx in range(x + 7, x + bw - 9, 12):
                if rnd.random() < win:
                    col = rnd.choice([YEL, YEL, YEL, CYAN, PINK])
                    cls = ' class="win"' if rnd.random() < .3 else ""
                    out.append(f'<rect{cls} x="{wx}" y="{wy}" width="5" height="7" fill="{col}" fill-opacity=".7" style="animation-delay:{rnd.uniform(0,7):.1f}s"/>')
        x += bw + rnd.randint(-4, 3)
    return "".join(out)


def halftone_field(cx, cy, rad, x0, x1, y0, y1, step=15, rmax=5.2, color=RED, op=.55):
    out = [f'<g fill="{color}" fill-opacity="{op}">']
    for y in range(y0, y1, step):
        off = step / 2 if (y // step) % 2 else 0
        for x in range(x0, x1, step):
            xx = x + off
            d = math.hypot(xx - cx, y - cy)
            r = rmax * (1 - d / rad)
            if r > .6:
                out.append(f'<circle cx="{xx:.0f}" cy="{y}" r="{r:.1f}"/>')
    return "".join(out) + "</g>"


def title_block(y, kicker, title, w=1280):
    return (f'<text class="m" x="{w/2}" y="{y-74}" font-size="14" fill="{RED}" text-anchor="middle" letter-spacing="6">{esc(kicker)}</text>'
            + misprint(w / 2, y, title, 56, anchor="middle", extra='letter-spacing="2"'))


# ======================================================================= HERO
def hero():
    W, H = 1280, 640
    MX, MY = 960, 300
    head = "M0 -215C150 -215 196 -84 180 40C164 164 92 226 0 230C-92 226-164 164-180 40C-196-84-150-215 0-215Z"
    eye = "M-20-28C-38-92-118-122-154-82C-180-42-154 22-98 24C-60 24-24 6-20-28Z"
    roles = ["NLP Researcher @ L3Cube Pune", "Full-stack builder · Go · React · Python", "LeetCode Knight · 1850+ rating"]
    css = f"""
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.rays{{transform-origin:{MX}px {MY}px;animation:spin 140s linear infinite}}
@keyframes float{{0%,100%{{transform:translate({MX}px,{MY}px)}}50%{{transform:translate({MX}px,{MY-12}px)}}}}
.maskg{{animation:float 6s ease-in-out infinite}}
@keyframes squint{{0%,82%,92%,100%{{transform:scaleY(1)}}86%,88%{{transform:scaleY(.3)}}}}
.eye{{transform-box:fill-box;transform-origin:center;animation:squint 5s ease-in-out infinite}}
@keyframes sl{{0%,89%,100%{{opacity:0;transform:none}}90%{{opacity:1;transform:translateX(26px)}}92%{{opacity:1;transform:translateX(-20px)}}94%{{opacity:0}}}}
.sl1{{animation:sl 4s steps(1) infinite}}.sl2{{animation:sl 4s steps(1) .15s infinite}}.sl3{{animation:sl 4s steps(1) .3s infinite}}
@keyframes type{{0%{{transform:scaleX(0)}}12%,30%{{transform:scaleX(1)}}31%,100%{{transform:scaleX(0)}}}}
@keyframes vis{{0%,30%{{opacity:1}}31%,100%{{opacity:0}}}}
.ty{{transform:scaleX(0);transform-box:fill-box;transform-origin:left;animation:type 12s steps(28) infinite}}
.rv{{opacity:0;animation:vis 12s steps(1) infinite}}
@keyframes bob{{0%,100%{{transform:translate(660px,150px)}}50%{{transform:translate(660px,195px)}}}}
.dangle{{animation:bob 5s ease-in-out infinite}}
"""
    defs = (
        f'<radialGradient id="redglow" cx="{MX}" cy="{MY}" r="560" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{RED}" stop-opacity=".55"/>'
        f'<stop offset=".45" stop-color="{CRIM}" stop-opacity=".25"/><stop offset="1" stop-color="{CRIM}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="fogB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/><stop offset="1" stop-color="{BLUE}" stop-opacity=".35"/></linearGradient>'
        f'<radialGradient id="skin" cx="-60" cy="-120" r="330" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#ff5a6e"/><stop offset=".45" stop-color="{RED}"/><stop offset="1" stop-color="#6d0614"/></radialGradient>'
        f'<linearGradient id="lens" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#cfe2ff"/></linearGradient>'
        f'<clipPath id="headc"><path d="{head}"/></clipPath>'
        + "".join(f'<clipPath id="band{i}"><rect x="-260" y="{y}" width="520" height="{hh}"/></clipPath>' for i, (y, hh) in enumerate([(-150, 26), (-10, 18), (110, 30)]))
        + f'<g id="mask"><path d="{head}" fill="url(#skin)"/><g clip-path="url(#headc)">{web(0, 10, 0, 360, 330, rings=8, spokes=17, color="#000", op=.55, sw=2.6)}</g>'
        + f'<path d="{head}" fill="none" stroke="#000" stroke-width="5"/>'
        + "".join(f'<g transform="scale({sx},1)"><g class="eye"><path d="{eye}" fill="url(#lens)" stroke="{BG}" stroke-width="15" stroke-linejoin="round"/>'
                  f'<path d="{eye}" fill="none" stroke="{CYAN}" stroke-opacity=".35" stroke-width="2" transform="translate(-3 -2) scale(.86)"/></g></g>' for sx in (1, -1))
        + '</g>'
    )
    rnd = random.Random(3)
    rays = "".join(
        f'<polygon points="{MX},{MY} {MX+1500*math.cos(a):.0f},{MY+1500*math.sin(a):.0f} {MX+1500*math.cos(a+.018):.0f},{MY+1500*math.sin(a+.018):.0f}" fill="#fff" fill-opacity="{rnd.uniform(.02,.07):.3f}"/>'
        for a in [i * 2 * math.pi / 64 + rnd.uniform(0, .05) for i in range(64)])
    role_svg = ""
    for i, r in enumerate(roles):
        txt = f"&gt; {esc(r)}"
        n = len(r) + 2
        role_svg += (f'<g class="rv" style="animation-delay:{i*4}s"><clipPath id="rc{i}"><rect class="ty" style="animation-delay:{i*4}s;animation-timing-function:steps({n})" x="80" y="462" width="{n*12.1+20:.0f}" height="30"/></clipPath>'
                     f'<text clip-path="url(#rc{i})" class="m" x="80" y="484" font-size="20" font-weight="600" fill="{CYAN}">{txt}</text></g>')
    stats = [("1850+", "LEETCODE KNIGHT"), ("03", "RESEARCH PAPERS"), ("8.42", "CGPA · PICT")]
    stat_svg = "".join(
        f'<g class="fu" style="animation-delay:{.5+i*.15}s"><text class="a" x="{80+i*190}" y="568" font-size="46" fill="{BONE}">{v}</text>'
        f'<text class="m" x="{82+i*190}" y="592" font-size="12" fill="{RED}" letter-spacing="2" font-weight="700">{l}</text>'
        + (f'<line x1="{80+i*190-22}" y1="530" x2="{80+i*190-22}" y2="596" stroke="{BONE}" stroke-opacity=".18"/>' if i else "") + "</g>"
        for i, (v, l) in enumerate(stats))
    body = (
        f'<rect width="{W}" height="{H}" fill="{BG}"/>'
        f'<g class="rays">{rays}</g>'
        f'<rect width="{W}" height="{H}" fill="url(#redglow)"/>'
        + halftone_field(MX, MY, 520, 480, W + 20, -10, H + 20)
        + web(W, 0, 90, 180, 260, rings=6, spokes=7, op=.22)
        + web(0, H, -90, 0, 200, rings=5, spokes=6, op=.12)
        + skyline(W, H, 11, lambda x: 90 if x < 640 else 190, x0=560)
        + f'<rect y="{H-220}" width="{W}" height="220" fill="url(#fogB)"/>'
        # mask: misprint shadows, main, glitch slices
        + f'<g class="maskg"><g class="fi">'
        f'<path class="jc" d="{head}" fill="{CYAN}" fill-opacity=".55"/><path class="jm" d="{head}" fill="{PINK}" fill-opacity=".55"/>'
        f'<use href="#mask"/>'
        + "".join(f'<g clip-path="url(#band{i})"><use class="sl{i+1}" href="#mask"/></g>' for i in range(3))
        + '</g></g>'
        # dangling spider
        + f'<g class="dangle"><line x1="0" y1="-400" x2="0" y2="0" stroke="{BONE}" stroke-opacity=".7" stroke-width="1.5"/>{spider(RED, s=.9)}</g>'
        # left copy
        + f'<g class="fu"><circle cx="86" cy="91" r="5" fill="{RED}" filter="url(#glow)"/>'
        f'<text class="m" x="102" y="96" font-size="15" fill="{BONE}" letter-spacing="4">EARTH-9021 <tspan fill="{RED}">//</tspan> PUNE, IN</text>'
        f'<line x1="380" y1="91" x2="520" y2="91" stroke="{BONE}" stroke-opacity=".25"/></g>'
        + f'<g class="fu" style="animation-delay:.1s">{misprint(76, 262, "HARIOM", 140)}</g>'
        + f'<g class="fu" style="animation-delay:.2s"><text class="a" x="76" y="404" font-size="140" fill="url(#dotR)" stroke="{RED}" stroke-width="3">INGLE</text></g>'
        + f'<g class="fu" style="animation-delay:.3s"><text class="m" x="80" y="446" font-size="17" fill="{BONE}" fill-opacity=".85"><tspan fill="{RED}">//</tspan> your friendly neighbourhood developer</text></g>'
        + role_svg
        + stat_svg
    )
    svg("hero.svg", W, H, "Hariom Ingle — your friendly neighbourhood developer", body, css, defs)


# ===================================================================== DIVIDER
def divider():
    W, H = 1280, 70
    css = "@keyframes crawl{from{transform:translate(-60px,22px) rotate(90deg)}to{transform:translate(1340px,22px) rotate(90deg)}}.crawl{animation:crawl 16s linear infinite}"
    body = (f'<path d="M0 26Q640 40 1280 26" stroke="{BONE}" stroke-opacity=".35" stroke-width="1.5" fill="none"/>'
            + "".join(f'<path d="M{x} {27+3*math.sin(x)} l-14 22 M{x} {27+3*math.sin(x)} l14 22" stroke="{BONE}" stroke-opacity=".12"/>' for x in range(80, 1280, 160))
            + "".join(f'<circle cx="{x}" cy="{26+14*(1-((x-640)/640)**2):.1f}" r="2.2" fill="{CYAN}" fill-opacity=".7"/>' for x in (210, 530, 870, 1110))
            + f'<g class="crawl">{spider(RED, s=.55)}</g>')
    svg("divider.svg", W, H, "divider", body, css, overlay=False, frame=False)


# ======================================================================= ABOUT
def about():
    W, H = 1280, 520
    CX, CY = 300, 300
    rows = [
        ("ALIAS", "Harry9021"),
        ("BASE", "Pune, India · Earth-9021"),
        ("ORIGIN", "B.E. IT @ PICT · CGPA 8.42"),
        ("DAY JOB", "NLP Researcher @ L3Cube Pune"),
        ("POWERS", "Low-resource NLP · Multilingual AI"),
        ("CURRENTLY", "Fine-tuning BERT for Marathi POS"),
        ("SIDE QUEST", "Writing research paper #3"),
        ("WEAKNESS", "“one more LeetCode problem” at 2am"),
    ]
    css = f"""
@keyframes ripple{{from{{transform:scale(.15);opacity:.9}}to{{transform:scale(1);opacity:0}}}}
.rp{{transform-origin:{CX}px {CY}px;animation:ripple 3.6s ease-out infinite}}
@keyframes sweep{{to{{transform:rotate(360deg)}}}}
.sw{{transform-origin:{CX}px {CY}px;animation:sweep 5s linear infinite}}
@keyframes zig{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
.zg{{animation:zig 1s ease-in-out infinite}}
"""
    defs = (f'<radialGradient id="rg" cx="{CX}" cy="{CY}" r="190" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{RED}" stop-opacity=".25"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="swg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{RED}" stop-opacity="0"/><stop offset="1" stop-color="{RED}" stop-opacity=".45"/></linearGradient>')
    radar = (f'<circle cx="{CX}" cy="{CY}" r="190" fill="url(#rg)"/>'
             + "".join(f'<circle cx="{CX}" cy="{CY}" r="{r}" fill="none" stroke="{BONE}" stroke-opacity=".12" stroke-dasharray="{"4 6" if r % 100 else "0"}"/>' for r in (60, 120, 180))
             + f'<line x1="{CX-190}" y1="{CY}" x2="{CX+190}" y2="{CY}" stroke="{BONE}" stroke-opacity=".08"/><line x1="{CX}" y1="{CY-190}" x2="{CX}" y2="{CY+190}" stroke="{BONE}" stroke-opacity=".08"/>'
             + f'<path class="sw" d="M{CX} {CY}L{CX+180} {CY}A180 180 0 0 0 {CX+180*math.cos(-.7):.1f} {CY+180*math.sin(-.7):.1f}Z" fill="url(#swg)"/>'
             + "".join(f'<circle class="rp" style="animation-delay:{i*1.2}s" cx="{CX}" cy="{CY}" r="185" fill="none" stroke="{RED}" stroke-width="2"/>' for i in range(3))
             + f'<g transform="translate({CX} {CY-30})">{spider(RED, s=1.5)}</g>'
             + "".join(f'<path class="zg" style="animation-delay:{k*.15}s" d="M{CX+sx*(46+k*14)} {CY-80-k*6}l{sx*8} -10l{-sx*6} -6l{sx*10} -12" stroke="{CYAN}" stroke-width="3" fill="none" stroke-linecap="round"/>'
                       for sx in (-1, 1) for k in range(3)))
    rows_svg = "".join(
        f'<g class="fu" style="animation-delay:{.15+i*.12:.2f}s">'
        f'<text class="m" x="600" y="{150+i*42}" font-size="14" fill="{RED}" letter-spacing="3" font-weight="700">{k}</text>'
        f'<line x1="740" y1="{145+i*42}" x2="770" y2="{145+i*42}" stroke="{BONE}" stroke-opacity=".2" stroke-dasharray="2 4"/>'
        f'<text class="m" x="785" y="{150+i*42}" font-size="18" fill="{BONE}">{esc(v)}</text>'
        f'<line x1="600" y1="{163+i*42}" x2="1200" y2="{163+i*42}" stroke="{BONE}" stroke-opacity=".06"/></g>'
        for i, (k, v) in enumerate(rows))
    body = (f'<rect width="{W}" height="{H}" fill="{BG2}"/>'
            + web(W, 0, 90, 180, 220, rings=5, spokes=6, op=.1)
            + radar
            + f'<text class="m" x="{CX}" y="{CY+232}" font-size="13" fill="{CYAN}" text-anchor="middle" letter-spacing="5">SPIDER-SENSE: TINGLING</text>'
            + f'<text class="m" x="600" y="56" font-size="14" fill="{RED}" letter-spacing="6">SUBJECT PROFILE · FILE 9021</text>'
            + misprint(596, 112, "SPIDER-SENSE // WHOAMI", 44)
            + rows_svg)
    svg("about.svg", W, H, "Spider-sense: about me", body, css, defs)


# ======================================================================= STACK
def stack():
    rows = [
        ("LANGUAGES", RED, ["Go", "Python", "TypeScript", "JavaScript", "C++"]),
        ("FRONTEND", CYAN, ["React", "Next.js", "Redux Toolkit", "Tailwind CSS", "Vite"]),
        ("BACKEND", YEL, ["Node.js", "Express.js", "Flask"]),
        ("ML / NLP", PINK, ["PyTorch", "HuggingFace", "scikit-learn", "Pandas", "NumPy"]),
        ("DATABASES", BLUE, ["PostgreSQL", "MongoDB", "MySQL", "SQLite"]),
        ("INFRA", "#2fd48a", ["AWS", "Docker", "NGINX"]),
        ("LEARNING", BONE, ["RAG systems", "LLM fine-tuning", "Go concurrency"]),
    ]
    W, H = 1280, 190 + len(rows) * 62
    out = [f'<rect width="{W}" height="{H}" fill="{BG}"/>',
           halftone_field(W, H, 520, 700, W + 20, H - 520, H + 20, rmax=4.5, color=BLUE, op=.35),
           web(0, 0, 0, 90, 230, rings=5, spokes=6, op=.12),
           title_block(112, "GEAR LOADOUT", "WEB-SHOOTER ARSENAL")]
    for i, (label, col, items) in enumerate(rows):
        y = 160 + i * 62
        out.append(f'<g class="fu" style="animation-delay:{i*.1:.1f}s">')
        out.append(f'<text class="m" x="80" y="{y+26}" font-size="12" fill="{BONE}" fill-opacity=".35">0{i+1}</text>'
                   f'<text class="a" x="112" y="{y+30}" font-size="26" fill="{col}" letter-spacing="1.5">{label}</text>')
        x, chips = 330, []
        for it in items:
            tl = len(it) * 9.6
            cw = tl + 46
            chips.append(f'<path d="M{x} {y}H{x+cw-10}L{x+cw} {y+10}V{y+40}H{x+10}L{x} {y+30}Z" fill="#0e0d18" stroke="{col}" stroke-opacity=".75" stroke-width="1.6"/>'
                         f'<rect x="{x+12}" y="{y+17}" width="6" height="6" fill="{col}"/>'
                         f'<text class="m" x="{x+28}" y="{y+26}" font-size="16" fill="{BONE}">{esc(it)}</text>')
            x += cw + 20
        out.append(f'<line class="strand" x1="300" y1="{y+20}" x2="{x}" y2="{y+20}" stroke="{col}" stroke-opacity=".4" stroke-width="1.5"/>')
        out.append("".join(chips) + "</g>")
    svg("stack.svg", W, H, "Web-shooter arsenal: tech stack", "".join(out))


# ==================================================================== RESEARCH
def research():
    W, H = 1280, 560
    cards = [
        ("EARTH-01", RED, ["LLM VS. BERT FOR", "MARATHI NER"],
         ["Benchmarking LLMs against", "BERT-family models on named", "entity recognition in a", "low-resource setting."]),
        ("EARTH-02", CYAN, ["LONG-RANGE NER WITH", "SLIDING WINDOW", "ATTENTION"],
         ["Keeping entity context across", "long paragraphs where standard", "transformers lose the plot."]),
        ("EARTH-03", PINK, ["MARATHI POS TAGGING", "DATASET + BERT", "FINE-TUNING"],
         ["A benchmark built from scratch:", "annotation pipeline through", "fine-tuning and evaluation."]),
    ]
    out = [f'<rect width="{W}" height="{H}" fill="{BG2}"/>', web(W, H, 180, 270, 260, rings=6, spokes=7, op=.1),
           title_block(112, "CLASSIFIED · L3CUBE PUNE NLP LAB", "MULTIVERSE FILES")]
    for i, (tag, col, title, desc) in enumerate(cards):
        x, y, w, h = 40 + i * 410, 160, 380, 350
        c = 34
        poly = f"M{x} {y}H{x+w-c}L{x+w} {y+c}V{y+h}H{x+c}L{x} {y+h-c}Z"
        t = "".join(f'<text class="a" x="{x+28}" y="{y+120+j*36}" font-size="30" fill="{BONE}" letter-spacing=".5">{esc(l)}</text>' for j, l in enumerate(title))
        ty = y + 120 + len(title) * 36 + 10
        d = "".join(f'<text class="m" x="{x+28}" y="{ty+j*22}" font-size="14" fill="{BONE}" fill-opacity=".65">{esc(l)}</text>' for j, l in enumerate(desc))
        out.append(
            f'<g class="fu" style="animation-delay:{i*.18:.2f}s"><path d="{poly}" fill="{BG}" stroke="{col}" stroke-opacity=".6" stroke-width="1.6"/>'
            + halftone_field(x + w, y, 220, x + 150, x + w, y, y + 160, step=11, rmax=3.2, color=col, op=.35)
            + f'<path d="{poly}" fill="none" stroke="{col}" stroke-width="1.6" stroke-opacity=".6"/>'
            f'<circle cx="{x+32}" cy="{y+40}" r="4" fill="{col}" filter="url(#glow)"/>'
            f'<text class="m" x="{x+46}" y="{y+45}" font-size="13" fill="{col}" letter-spacing="4" font-weight="700">{tag}</text>'
            f'<text class="a" x="{x+w-24}" y="{y+90}" font-size="84" fill="none" stroke="{col}" stroke-opacity=".35" stroke-width="1.5" text-anchor="end">0{i+1}</text>'
            + t + d
            + f'<g transform="rotate(-6 {x+w-92} {y+h-38})"><rect x="{x+w-160}" y="{y+h-58}" width="136" height="38" fill="none" stroke="{RED}" stroke-width="2.5"/>'
            f'<text class="a" x="{x+w-92}" y="{y+h-29}" font-size="24" fill="{RED}" text-anchor="middle" letter-spacing="3">AUTHORED</text></g></g>')
    svg("research.svg", W, H, "Multiverse files: research papers", "".join(out))


# ================================================================ DAILY WEB
def news():
    W, H = 1280, 620
    INK = "#141218"
    PAPER = "#ece4d3"
    defs = ('<filter id="ink"><feTurbulence type="fractalNoise" baseFrequency=".04" numOctaves="3" result="n"/>'
            '<feDisplacementMap in="SourceGraphic" in2="n" scale="1.1"/></filter>'
            f'<pattern id="dotK" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.3" fill="{INK}"/></pattern>'
            '<clipPath id="photo"><rect x="820" y="210" width="400" height="300"/></clipPath>')
    items = [
        ("CODEFORCES", "Rating climbs past 1200; rivals nervous."),
        ("PULZION '24", "Ranked 32nd at PICT's flagship fest."),
        ("SIH", "Team makes college Top 25 at Smart India Hackathon."),
        ("L3CUBE LAB", "Three Marathi NLP papers authored."),
        ("PROBLEMS", "150+ solved across LC · CF · CodeChef."),
    ]
    rnd = random.Random(5)
    photo = (f'<rect x="820" y="210" width="400" height="300" fill="#d9cfbb"/>'
             f'<g clip-path="url(#photo)">'
             + halftone_field(1120, 260, 360, 810, 1230, 200, 520, step=9, rmax=3.6, color=INK, op=.55)
             + skyline(1230, 510, 8, lambda x: 120, x0=810, x1=1230, color=INK, win=0)
             + f'<path d="M920 210Q960 260 1030 290" stroke="{INK}" stroke-width="2" fill="none"/>'
             + f'<g transform="translate(1030 290) rotate(-30)">{spider(INK, s=1.4, eyes=False)}</g>'
             + '</g>'
             f'<rect x="820" y="210" width="400" height="300" fill="none" stroke="{INK}" stroke-width="3"/>')
    out = [f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
           f'<rect width="{W}" height="{H}" filter="url(#grain)" opacity=".18"/>',
           f'<g filter="url(#ink)">',
           f'<rect x="40" y="34" width="{W-80}" height="6" fill="{INK}"/>',
           f'<text class="a" x="{W/2}" y="130" font-size="92" fill="{INK}" text-anchor="middle" letter-spacing="4">THE DAILY WEB</text>',
           f'<rect x="40" y="148" width="{W-80}" height="3" fill="{INK}"/><rect x="40" y="185" width="{W-80}" height="1.5" fill="{INK}"/>',
           f'<text class="m" x="44" y="172" font-size="13" fill="{INK}" letter-spacing="2" font-weight="700">VOL. 2026 · NO. 9021</text>',
           f'<text class="m" x="{W/2}" y="172" font-size="13" fill="{INK}" letter-spacing="2" text-anchor="middle" font-weight="700">ACHIEVEMENTS EDITION</text>',
           f'<text class="m" x="{W-44}" y="172" font-size="13" fill="{INK}" letter-spacing="2" text-anchor="end" font-weight="700">PUNE · ONE RUPEE</text>',
           f'<text class="a" x="44" y="270" font-size="70" fill="{INK}">LOCAL DEV CRACKS</text>',
           f'<text class="a" x="44" y="346" font-size="70" fill="{RED}">LEETCODE KNIGHT!</text>',
           f'<text class="m" x="46" y="382" font-size="16" fill="{INK}" font-style="italic">1850+ rating. Witnesses describe the DP solutions as “frankly uncanny.”</text>',
           f'<rect x="44" y="404" width="740" height="1.5" fill="{INK}"/>',
           f'<text class="m" x="44" y="432" font-size="12" fill="{INK}" letter-spacing="3" font-weight="800">ALSO IN THIS ISSUE</text>']
    for i, (k, v) in enumerate(items):
        y = 462 + i * 28
        out.append(f'<text class="m" x="44" y="{y}" font-size="15" fill="{INK}"><tspan font-weight="800">{esc(k)}</tspan> — {esc(v)}</text>')
    out += [photo,
            f'<text class="m" x="820" y="538" font-size="13" fill="{INK}" font-style="italic">Above: suspect spotted near PICT. Menace or developer?</text>',
            f'<rect x="800" y="200" width="1.5" height="350" fill="{INK}"/>',
            f'<rect x="40" y="{H-40}" width="{W-80}" height="3" fill="{INK}"/>',
            '</g>',
            f'<g transform="rotate(10 1150 240)"><circle cx="1150" cy="240" r="56" fill="{RED}"/><circle cx="1150" cy="240" r="48" fill="none" stroke="{PAPER}" stroke-width="2" stroke-dasharray="3 4"/>'
            f'<text class="a" x="1150" y="236" font-size="20" fill="{PAPER}" text-anchor="middle">EXCLUSIVE</text>'
            f'<text class="m" x="1150" y="256" font-size="11" fill="{PAPER}" text-anchor="middle" font-weight="800">PHOTOS</text></g>']
    svg("daily-web.svg", W, H, "The Daily Web: achievements", "".join(out), defs=defs, overlay=False, frame=False)


# ===================================================================== CONNECT
def connect():
    W, H = 1280, 420
    SX, SY = 860, 120
    rnd = random.Random(9)
    css = """
@keyframes beam{0%,100%{opacity:.5}50%{opacity:.8}}.beam{animation:beam 3.5s ease-in-out infinite}
@keyframes rain{from{transform:translate(0,-60px)}to{transform:translate(-40px,460px)}}.rn{animation:rain linear infinite}
"""
    defs = (f'<linearGradient id="bm" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff3dc" stop-opacity=".85"/><stop offset="1" stop-color="#fff3dc" stop-opacity=".04"/></linearGradient>'
            f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#2a0712"/></linearGradient>'
            f'<radialGradient id="halo"><stop offset=".55" stop-color="#fff3dc" stop-opacity=".5"/><stop offset="1" stop-color="#fff3dc" stop-opacity="0"/></radialGradient>'
            '<filter id="blur"><feGaussianBlur stdDeviation="10"/></filter>')
    rain = "".join(
        f'<line class="rn" style="animation-duration:{rnd.uniform(.7,1.3):.2f}s;animation-delay:-{rnd.uniform(0,1.3):.2f}s" '
        f'x1="{(x:=rnd.randint(0,W+60))}" y1="{(y:=rnd.randint(-60,H-60))}" x2="{x-5}" y2="{y+22}" stroke="#bcd3ff" stroke-opacity="{rnd.uniform(.12,.3):.2f}"/>'
        for _ in range(110))
    body = (f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
            f'<polygon class="beam" points="{SX-14},{H} {SX+14},{H} {SX+120},{SY} {SX-120},{SY}" fill="url(#bm)" filter="url(#blur)"/>'
            f'<polygon class="beam" points="{SX-10},{H} {SX+10},{H} {SX+92},{SY} {SX-92},{SY}" fill="url(#bm)"/>'
            f'<circle cx="{SX}" cy="{SY}" r="130" fill="url(#halo)"/><circle cx="{SX}" cy="{SY}" r="82" fill="#fff3dc" fill-opacity=".92"/>'
            f'<g transform="translate({SX} {SY-28})">{spider("#0a0a0f", s=1.15, eyes=False)}</g>'
            + rain
            + skyline(W, H, 21, lambda x: 130)
            + f'<rect y="{H-60}" width="{W}" height="60" fill="{BLUE}" fill-opacity=".08"/>'
            + f'<text class="m" x="80" y="96" font-size="14" fill="{RED}" letter-spacing="6">SIGNAL STATUS: LIVE</text>'
            + misprint(76, 168, "SPIDER-SIGNAL", 76)
            + f'<text class="m" x="80" y="208" font-size="18" fill="{BONE}" fill-opacity=".85">Need a hand with NLP, ML or full-stack? Swing by.</text>'
            + f'<text class="m" x="80" y="240" font-size="15" fill="{CYAN}">→ open-source · research collabs · CP discussions</text>')
    svg("connect.svg", W, H, "Spider-signal: let's connect", body, css, defs)


if __name__ == "__main__":
    for fn in (hero, divider, about, stack, research, news, connect):
        fn()
