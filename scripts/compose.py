"""Composes the profile art from the raw output of the two generators.

in:  profile-3d-contrib/city-raw.svg, snake-raw.svg
out: profile-3d-contrib/hero-{night,day}.svg, trail-{night,day}.svg
     assets/card-*-{night,day}.svg  (with --cards)
     DIR/*-{night,day}.svg  (with --banners DIR)
"""
import base64
import math
import random
import re
import sys
from pathlib import Path

OUT = Path("profile-3d-contrib")
FONT = base64.b64encode(Path("assets/geist-subset.woff2").read_bytes()).decode()

NIGHT = dict(
    name="night", bg=("#0b0b0e", "#15141a"), edge="#ffffff14", ink="#f5f5f7", sub="#a2a2ad", faint="#26262e",
    tile="#17171d", tile_line="#22222a", accent="#ff8a4c", hot="#ffd9b0",
    left=("#2b2b34", "#131318"), right=("#1f1f27", "#0e0e12"), roof=("#34343f", "#3c3c49", "#474756", "#5a5a6c"),
    win=("#ffb877", .95), shadow=None,
    grid=("#1b1b22", "#43291d", "#7d4326", "#c4622f", "#ff8a4c"), snake="#f5f5f7")
DAY = dict(
    name="day", bg=("#f7f8f9", "#e4e7eb"), edge="#0000000f", ink="#15161a", sub="#5c616b", faint="#d3d8de",
    tile="#e3e7eb", tile_line="#d5dae0", accent="#e8551c", hot="#e8551c",
    left=("#ffffff", "#e6e9ed"), right=("#d4d9df", "#bcc3cb"), roof=("#ffffff", "#ffffff", "#ffffff", "#e8551c"),
    win=("#8f99a6", .75), shadow="#5a6673",
    grid=("#dfe3e8", "#f6cfbd", "#f2a380", "#ec7a4a", "#e8551c"), snake="#15161a")

BASE_CSS = (f"@font-face{{font-family:G;src:url(data:font/woff2;base64,{FONT}) format('woff2');font-weight:300 700}}"
            "text{font-family:G,system-ui,sans-serif}")
CALM = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def pts(*p):
    return " ".join(f"{n(x)},{n(y)}" for x, y in p)


def read_days(svg):
    """Every day in the raw city: week, weekday, level 0-4 and height."""
    days = []
    for g in re.findall(r'<g transform="translate\([\d.]+ [\d.]+\)">.*?</g>', svg, re.S):
        x, y = map(float, re.match(r'<g transform="translate\(([\d.]+) ([\d.]+)\)', g).groups())
        level = re.search(r"pattern_(\d)_top", g)
        left = re.search(r'height="([\d.]+)" transform="skewY\(30\) scale\([\d.]+ ([\d.]+)\)', g)
        if level and left:
            h = float(left[1]) * float(left[2])
            days.append((x, y + h, int(level[1]), h))
    if len(days) < 300:
        raise SystemExit(f"only {len(days)} days found, the city tool's output has changed")
    dx, dy = 20, 20 * math.tan(math.pi / 6)
    x0, y0 = days[0][0], min(d[1] for d in days)
    a = [((x - x0) / dx, (y - y0) / dy) for x, y, *_ in days]
    out = [(round((p + q) / 2), round((q - p) / 2), lv, h) for (p, q), (_, _, lv, h) in zip(a, days)]
    low = min(d for _, d, *_ in out)
    return [(w, d - low, lv, h) for w, d, lv, h in out]


def hero(t, days, total):
    W, H, DX, DY, K = 1280, 820, 19.6, 8.6, .86
    rng = random.Random(593)
    last = max(w for w, *_ in days)
    ox, oy = 62 + 7 * DX, 262
    slope = math.degrees(math.atan(DY / DX))
    fw = DX * K

    def pos(w, d):
        return ox + (w - d) * DX, oy + (w + d) * DY + DY

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Shailesh Kharat, full-stack developer. {total} contributions in the last year.">',
         f'<style>{BASE_CSS}'
         '.b{animation:rise 1.7s cubic-bezier(.16,1,.3,1) both}@keyframes rise{from{transform:scaleY(.02)}}'
         '.f{animation:in 1.4s cubic-bezier(.16,1,.3,1) both}@keyframes in{from{opacity:0;transform:translateY(22px)}}'
         '.w{animation:blink 11s steps(1) infinite}@keyframes blink{0%,100%{opacity:0}46%{opacity:.8}71%{opacity:0}}'
         '.p{animation:pulse 3.6s ease-in-out infinite}@keyframes pulse{50%{opacity:.15}}'
         f'.car{{fill:none;stroke-linecap:round;animation:run linear infinite}}@keyframes run{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-2000}}}}{CALM}</style><defs>',
         f'<linearGradient id="bg" x1="0" y1="0" x2=".5" y2="1"><stop stop-color="{t["bg"][0]}"/><stop offset="1" stop-color="{t["bg"][1]}"/></linearGradient>',
         f'<radialGradient id="glow"><stop stop-color="{t["accent"]}" stop-opacity=".5"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>',
         f'<linearGradient id="l" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{t["left"][0]}"/><stop offset="1" stop-color="{t["left"][1]}"/></linearGradient>',
         f'<linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{t["right"][0]}"/><stop offset="1" stop-color="{t["right"][1]}"/></linearGradient>',
         f'<clipPath id="c"><rect width="{W}" height="{H}" rx="28"/></clipPath>']
    # Window patterns: three columns per wall, more light the busier the day.
    lit = {1: .3, 2: .42, 3: .58, 4: .8} if t["name"] == "night" else {1: 1, 2: 1, 3: 1, 4: 1}
    for lv in range(1, 5):
        for v in range(4):
            cells = "".join(
                f'<rect x="{n(1.9 + c * fw / 3.25)}" y="{n(3 + r * 6.4)}" width="2.9" height="3.7" opacity="{rng.choice((1, .85, .6)) if t["name"] == "night" else 1}"/>'
                for r in range(10) for c in range(3) if rng.random() < lit[lv])
            o.append(f'<pattern id="w{lv}{v}" width="{n(fw)}" height="64" patternUnits="userSpaceOnUse"><g fill="{t["win"][0]}">{cells}</g></pattern>')
    o.append(f'</defs><g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="url(#bg)"/>')

    def tile(cx, cy, k=K):
        a, b = DX * k, DY * k
        return (cx, cy - b), (cx + a, cy), (cx, cy + b), (cx - a, cy)

    # The site: a slab, its edge, and one plate per day.
    c0, c1, c2, c3 = pos(0, 0), pos(last, 0), pos(last, 6), pos(0, 6)
    N, Ee, So, We = (c0[0], c0[1] - DY * 1.7), (c1[0] + DX * 1.7, c1[1]), (c2[0], c2[1] + DY * 1.7), (c3[0] - DX * 1.7, c3[1])
    deep = 9
    if t["name"] == "night":
        o.append(f'<ellipse cx="960" cy="600" rx="560" ry="250" fill="url(#glow)" opacity=".34"/>')
    else:
        o.append(f'<polygon points="{pts((We[0], We[1] + deep), (So[0], So[1] + deep), (Ee[0], Ee[1] + deep), (Ee[0] + 34, Ee[1] + 34), (So[0] + 26, So[1] + 42), (We[0] + 26, We[1] + 40))}" fill="#5a6673" opacity=".13"/>')
    o.append(f'<polygon points="{pts(We, So, (So[0], So[1] + deep), (We[0], We[1] + deep))}" fill="{t["left"][1]}"/>'
             f'<polygon points="{pts(So, Ee, (Ee[0], Ee[1] + deep), (So[0], So[1] + deep))}" fill="{t["right"][1]}"/>'
             f'<polygon points="{pts(N, Ee, So, We)}" fill="{t["tile_line"]}"/>')
    o.append(f'<path fill="{t["tile"]}" d="' + "".join("M" + "L".join(f"{n(x)} {n(y)}" for x, y in tile(*pos(w, d), .93)) + "Z" for w, d, *_ in days) + '"/>')

    built = sorted((x for x in days if x[2]), key=lambda x: (x[0] + x[1], x[0]))
    height = lambda h: 5 + (h - 3) * 1.62
    if t["shadow"]:
        s = []
        for w, d, lv, h in built:
            (a, b, c, e), z = tile(*pos(w, d)), height(h) * .62
            sh = lambda p: (p[0] + z, p[1] + z * .16)
            s.append("M" + "L".join(f"{n(x)} {n(y)}" for x, y in (a, sh(a), sh(b), sh(c), c, e)) + "Z")
        o.append(f'<path class="f" style="animation-delay:.9s" fill="{t["shadow"]}" opacity=".2" d="{"".join(s)}"/>')
    else:
        for w, d, lv, h in built:
            if lv >= 3:
                x, y = pos(w, d)
                r = 34 if lv == 3 else 64
                o.append(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{r}" ry="{n(r * .45)}" fill="url(#glow)" opacity="{.5 if lv == 3 else .85}"/>')

    top = max(h for *_, h in built)
    for w, d, lv, h in built:
        (x, y), z = pos(w, d), height(h)
        a, b, c, e = tile(x, y)
        up = lambda p: (p[0], p[1] - z)
        v = rng.randrange(4)
        L = f'transform="translate({n(e[0])} {n(e[1] - z)}) skewY({n(slope)})" width="{n(fw)}" height="{n(z)}"'
        R = f'transform="translate({n(c[0])} {n(c[1] - z)}) skewY({n(-slope)})" width="{n(fw)}" height="{n(z)}"'
        o.append(f'<g class="b" style="transform-origin:{n(x)}px {n(y)}px;animation-delay:{n(.25 + w * .022 + d * .03)}s">'
                 f'<rect {L} fill="url(#l)"/><rect {R} fill="url(#r)"/>'
                 f'<rect {L} fill="url(#w{lv}{v})" opacity="{t["win"][1]}"/><rect {R} fill="url(#w{lv}{(v + 1) % 4})" opacity="{t["win"][1] * .72:.2f}"/>'
                 f'<polygon points="{pts(up(a), up(b), up(c), up(e))}" fill="{t["roof"][lv - 1]}"/>')
        if lv == 4:
            i = [((p[0] - x) * .5 + x, (p[1] - y) * .5 + y - z) for p in (a, b, c, e)]
            o.append(f'<polygon class="p" style="animation-delay:-{n(rng.random() * 3.6)}s" points="{pts(*i)}" fill="{t["accent"] if t["name"] == "night" else "#fff"}"/>')
        elif lv > 1 and t["name"] == "night" and rng.random() < .3:
            o.append(f'<rect class="w" style="animation-delay:-{n(rng.random() * 11)}s" transform="translate({n(e[0])} {n(e[1] - z)}) skewY({n(slope)})" x="{n(1.9 + rng.randrange(3) * fw / 3.25)}" y="3" width="2.9" height="3.7" fill="{t["hot"]}"/>')
        o.append("</g>")

    # Light running along the front of the site.
    front = f"M{n(We[0])} {n(We[1] + 1)}L{n(So[0])} {n(So[1] + 1)}L{n(Ee[0])} {n(Ee[1] + 1)}"
    for dash, dur, delay, width, op in ((90, 9, 0, 2.4, 1), (46, 13, 5, 1.8, .7), (130, 17, 9, 1.6, .5)):
        o.append(f'<path class="car" d="{front}" stroke="{t["accent"]}" stroke-width="{width}" opacity="{op}" stroke-dasharray="{dash} {2000 - dash}" style="animation-duration:{dur}s;animation-delay:-{delay}s"/>')

    o.append(f'<text class="f" x="50" y="164" font-size="158" font-weight="600" textLength="1176" lengthAdjust="spacing" fill="{t["ink"]}">Shailesh Kharat</text>'
             f'<text class="f" style="animation-delay:.15s" x="1222" y="222" text-anchor="end" font-size="31" fill="{t["sub"]}">Full-stack developer. Web, mobile, desktop and AI.</text>'
             f'<text class="f" style="animation-delay:.5s" x="56" y="712" font-size="104" font-weight="300" letter-spacing="-5" fill="{t["ink"]}">{total}</text>'
             f'<text class="f" style="animation-delay:.6s" x="60" y="762" font-size="30" fill="{t["sub"]}">contributions in the last year</text></g>'
             f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="27.5" fill="none" stroke="{t["edge"]}"/></svg>')
    return "".join(o)


def trail(t, raw):
    inner = re.sub(r"^<svg[^>]*>", "", raw.strip())
    inner = re.sub(r"</svg>$", "", inner)
    colours = {"cb": "#0000", "cs": t["snake"], "ce": t["grid"][0], **{f"c{i}": c for i, c in enumerate(t["grid"])}}
    inner, hit = re.subn(r":root\{[^}]*\}", ":root{" + ";".join(f"--{k}:{v}" for k, v in colours.items()) + "}", inner, count=1)
    if not hit:
        raise SystemExit("snake colours not found, the snake tool's output has changed")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 264" role="img" aria-label="A snake eating the contribution grid">'
            f'<defs><linearGradient id="bg" x1="0" y1="0" x2=".5" y2="1"><stop stop-color="{t["bg"][0]}"/><stop offset="1" stop-color="{t["bg"][1]}"/></linearGradient></defs>'
            f'<style>.u{{display:none}}{CALM}</style>'
            f'<rect x=".5" y=".5" width="1279" height="263" rx="27.5" fill="url(#bg)" stroke="{t["edge"]}"/>'
            f'<svg x="30" y="30" width="1220" height="204" viewBox="-6 -20 860 143">{inner}</svg></svg>')


def cards(t, wide=False):
    A, I, S, F = t["accent"], t["ink"], t["sub"], t["faint"]
    rng = random.Random(7)

    chat = "".join(
        f'<rect class="m" style="animation-delay:{d}s" x="{x}" y="{y}" width="{w}" height="40" rx="20" fill="{c}"/>'
        for x, y, w, c, d in ((40, 32, 236, F, 0), (300, 84, 280, A, .5), (388, 132, 192, A, .75)))
    dots = "".join(f'<circle class="dot" style="animation-delay:{i * .18}s" cx="{72 + i * 24}" cy="204" r="5.5" fill="{S}"/>' for i in range(3))
    chat += f'<g class="m" style="animation-delay:1.5s"><rect x="40" y="184" width="112" height="40" rx="20" fill="{F}"/>{dots}</g>'

    fetch = "".join(
        f'<rect x="40" y="{36 + i * 17}" width="540" height="7" rx="3.5" fill="{F}"/>'
        f'<rect class="bar" style="animation-duration:{n(5 + rng.random() * 3)}s;animation-delay:-{n(rng.random() * 5)}s;transform-origin:40px 0" x="40" y="{36 + i * 17}" width="540" height="7" rx="3.5" fill="{A}" opacity="{n(1 - i * .09)}"/>'
        for i in range(8))

    rank = ""
    for r in range(4):
        for c in range(13):
            dist = math.hypot(c - 8, (r - 1.5) * 1.1)
            rank += (f'<circle class="ping" style="animation-delay:{n(dist * .22)}s" cx="{46 + c * 44}" cy="{44 + r * 42}" r="{n(max(3.5, 13 - dist * 1.7))}" '
                     f'fill="{A if dist < 3.4 else F}" opacity="{n(max(.35, 1 - dist * .14)) if dist < 3.4 else 1}"/>')

    omr = "".join(
        f'<rect x="40" y="{38 + r * 30}" width="{w1}" height="9" rx="4.5" fill="{F}"/><rect x="250" y="{38 + r * 30}" width="{w2}" height="9" rx="4.5" fill="{F}"/>'
        + (f'<path class="tick" style="animation-delay:{n(r * .55)}s" d="M546 {42 + r * 30}l7 7 14-15" fill="none" stroke="{A}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>' if r in (0, 2, 3) else "")
        for r, (w1, w2) in enumerate(((150, 210), (120, 180), (170, 230), (132, 200), (156, 170))))
    omr += f'<rect class="scan" x="28" y="28" width="564" height="2.5" rx="1.25" fill="{A}"/>'

    def page(x, full):
        b = f'<rect x="{x}" y="30" width="250" height="180" rx="12" fill="none" stroke="{F}" stroke-width="2.5"/>'
        for i, (dx, y, w, h, js) in enumerate(((20, 52, 90, 10, 0), (20, 78, 210, 44, 1), (20, 136, 98, 40, 1), (132, 136, 98, 40, 0))):
            if full or not js:
                b += f'<rect {"class=reveal" if js else ""} x="{x + dx}" y="{y}" width="{w}" height="{h}" rx="6" fill="{A if js else F}"/>'
            else:
                b += f'<rect x="{x + dx}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{F}" stroke-width="2" stroke-dasharray="5 6"/>'
        return b.replace("class=reveal", 'class="reveal"')
    seo = page(40, False) + page(330, True)

    petals = ""
    for ring, (count, rad, ln, wd, op) in enumerate(((8, 26, 34, 15, 1), (16, 66, 38, 13, .75), (24, 112, 40, 11, .5), (32, 160, 42, 10, .3))):
        p = "".join(f'<ellipse cx="0" cy="{-rad - ln / 2}" rx="{wd / 2}" ry="{ln / 2}" transform="rotate({n(360 / count * i)})"/>' for i in range(count))
        petals += f'<g class="spin" style="animation-duration:{60 + ring * 30}s;animation-direction:{"reverse" if ring % 2 else "normal"}" fill="none" stroke="{A}" stroke-width="2.5" opacity="{op}">{p}</g>'
    fest = f'<g transform="translate(310 214)"><circle r="11" fill="{A}"/>{petals}</g>'

    items = {
        "whatsapp": ("WhatsApp Lead Bot", "AI chats, CRM and billing in one SaaS", "TypeScript, React, PostgreSQL, Gemini", chat),
        "hyperfetch": ("HyperFetch Pro", "Resumable downloads, native on Windows", "C#, WinUI 3, TypeScript", fetch),
        "localapex": ("LocalApex", "Google rankings and reviews, on your phone", "Flutter, Dart, Firebase", rank),
        "omr": ("OMR Utility", "Printed lists into clean, editable tables", "Python, OpenCV, Claude, Gemini", omr),
        "signalstack": ("SignalStack", "Sees a page the way crawlers do", "Node, Fastify, React, Playwright", seo),
        "ganeshotsav": ("Ganeshotsav", "Runs a neighbourhood festival, end to end", "PHP, Laravel, Filament", fest),
    }
    css = ('.m{animation:msg 7s cubic-bezier(.16,1,.3,1) infinite both}@keyframes msg{0%{opacity:0;transform:translateY(16px)}9%,88%{opacity:1;transform:none}96%,100%{opacity:0}}'
           '.dot{animation:dot 1.2s ease-in-out infinite}@keyframes dot{50%{opacity:.25}}'
           '.bar{animation:fill 6s cubic-bezier(.5,0,.3,1) infinite}@keyframes fill{0%{transform:scaleX(.02)}82%,100%{transform:scaleX(1)}}'
           '.ping{animation:ping 3.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes ping{0%,60%,100%{transform:scale(1)}25%{transform:scale(1.28)}}'
           '.scan{animation:scan 5s ease-in-out infinite alternate}@keyframes scan{to{transform:translateY(152px)}}'
           '.tick{stroke-dasharray:34;animation:tick 5s ease-out infinite}@keyframes tick{0%{stroke-dashoffset:34}14%,100%{stroke-dashoffset:0}}'
           '.reveal{animation:rev 5s cubic-bezier(.16,1,.3,1) infinite}@keyframes rev{0%,12%{opacity:0}34%,92%{opacity:1}100%{opacity:0}}'
           '.spin{animation:spin linear infinite}@keyframes spin{to{transform:rotate(360deg)}}' + CALM)
    for key, (title, line, stack, art) in items.items():
        if wide:
            yield key, (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 300" role="img" aria-label="{title}. {line}. {stack}.">'
                f'<style>{BASE_CSS}{css}</style><defs><linearGradient id="bg" x1="0" y1="0" x2=".5" y2="1"><stop stop-color="{t["bg"][0]}"/><stop offset="1" stop-color="{t["bg"][1]}"/></linearGradient>'
                '<clipPath id="k"><rect width="620" height="301"/></clipPath></defs>'
                f'<rect x=".75" y=".75" width="1278.5" height="298.5" rx="28" fill="url(#bg)" stroke="{t["edge"]}" stroke-width="1.5"/>'
                f'<g transform="translate(706 34) scale(.88)" clip-path="url(#k)">{art}</g>'
                f'<text x="54" y="142" font-size="70" font-weight="600" letter-spacing="-2.8" fill="{I}">{title}</text>'
                f'<text x="57" y="192" font-size="29" fill="{S}">{line}</text>'
                f'<text x="57" y="236" font-size="25" fill="{A}">{stack}</text></svg>')
            continue
        yield key, (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 400" role="img" aria-label="{title}. {line}. {stack}.">'
            f'<style>{BASE_CSS}{css}</style><defs><linearGradient id="bg" x1="0" y1="0" x2=".5" y2="1"><stop stop-color="{t["bg"][0]}"/><stop offset="1" stop-color="{t["bg"][1]}"/></linearGradient>'
            '<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            '<mask id="k" maskUnits="userSpaceOnUse" x="0" y="0" width="620" height="244"><rect width="620" height="244" fill="url(#fade)"/></mask></defs>'
            f'<rect x=".75" y=".75" width="618.5" height="398.5" rx="24" fill="url(#bg)" stroke="{t["edge"]}" stroke-width="1.5"/>'
            f'<g mask="url(#k)">{art}</g>'
            f'<text x="38" y="296" font-size="46" font-weight="600" letter-spacing="-1.6" fill="{I}">{title}</text>'
            f'<text x="40" y="334" font-size="25" fill="{S}">{line}</text>'
            f'<text x="40" y="370" font-size="21" fill="{A}">{stack}</text></svg>')


if __name__ == "__main__":
    if "--cards" in sys.argv:
        for theme in (NIGHT, DAY):
            for key, svg in cards(theme):
                Path(f"assets/card-{key}-{theme['name']}.svg").write_text(svg)
    elif "--banners" in sys.argv:  # wide versions for the project READMEs
        dest = Path(sys.argv[sys.argv.index("--banners") + 1])
        for theme in (NIGHT, DAY):
            for key, svg in cards(theme, wide=True):
                (dest / f"{key}-{theme['name']}.svg").write_text(svg)
    else:
        raw = (OUT / "city-raw.svg").read_text()
        total = f'{int(re.search(r">([\d,]+)</text><text[^>]*>contributions<", raw)[1].replace(",", "")):,}'
        days = read_days(raw)
        snake = (OUT / "snake-raw.svg").read_text()
        for theme in (NIGHT, DAY):
            (OUT / f"hero-{theme['name']}.svg").write_text(hero(theme, days, total))
            (OUT / f"trail-{theme['name']}.svg").write_text(trail(theme, snake))
