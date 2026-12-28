"""Writes assets/banner-{night,day}.svg."""
import random
from pathlib import Path


def banner(sky, ink, sub, far, near, glow, stars):
    rng = random.Random(18)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 340" role="img" aria-label="Shailesh Kharat, full stack developer">'
           '<style>text{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}'
           '.w{animation:w 9s steps(1) infinite}@keyframes w{0%,100%{opacity:1}55%{opacity:.12}80%{opacity:1}}'
           '.s{animation:s 5s ease-in-out infinite}@keyframes s{50%{opacity:.15}}'
           '.t{animation:t 1.1s cubic-bezier(.2,.7,.2,1) both}@keyframes t{from{opacity:0;transform:translateY(18px)}}'
           '@media(prefers-reduced-motion:reduce){.w,.s,.t{animation:none}}</style>'
           f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{sky[0]}"/><stop offset="1" stop-color="{sky[1]}"/></linearGradient>'
           '<clipPath id="c"><rect width="1280" height="340" rx="24"/></clipPath></defs><g clip-path="url(#c)">'
           '<rect width="1280" height="340" fill="url(#g)"/>']
    if stars:
        out += [f'<circle class="s" cx="{rng.randint(0, 1280)}" cy="{rng.randint(5, 230)}" r="{rng.choice((.9, 1.3, 1.8))}" fill="#dfe6ff" style="animation-delay:-{rng.random() * 5:.1f}s"/>' for _ in range(80)]
    x = -10
    while x < 1280:
        w, h = rng.randint(40, 80), rng.randint(60, 120)
        out.append(f'<rect x="{x}" y="{340 - h}" width="{w}" height="{h}" fill="{far}"/>')
        x += w
    x = -20
    while x < 1280:
        w, h = rng.choice((44, 58, 72)), rng.randint(28, 88)
        out.append(f'<rect x="{x}" y="{340 - h}" width="{w}" height="{h}" fill="{near}"/>')
        for wy in range(340 - h + 9, 334, 14):
            for wx in range(x + 8, x + w - 9, 14):
                if rng.random() < .55:
                    live = f' class="w" style="animation-delay:-{rng.random() * 9:.1f}s"' if rng.random() < .3 else ""
                    out.append(f'<rect x="{wx}" y="{wy}" width="6" height="8" fill="{glow}"{live}/>')
        x += w + rng.choice((0, 4, 10))
    out.append(f'<text class="t" x="640" y="128" text-anchor="middle" font-size="76" font-weight="800" letter-spacing="-2" fill="{ink}">Shailesh Kharat</text>'
               f'<text class="t" style="animation-delay:.25s" x="640" y="178" text-anchor="middle" font-size="27" fill="{sub}">I build web and mobile products with PHP and Flutter</text></g></svg>')
    return "".join(out)


Path("assets/banner-night.svg").write_text(banner(("#070b1d", "#2c2350"), "#ffffff", "#c3cbf0", "#1d2347", "#0e1430", "#ffd166", True))
Path("assets/banner-day.svg").write_text(banner(("#bfe0f7", "#fdf0de"), "#1f2d3d", "#40536a", "#efc9a2", "#c9622f", "#ffe9c9", False))
