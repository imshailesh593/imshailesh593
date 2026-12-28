"""Puts a sky behind the generated city: stars and a comet, or drifting clouds."""
import random
import re
from pathlib import Path

OUT = Path("profile-3d-contrib")
BG = re.compile(r'<rect[^>]*class="fill-bg"[^>]*>(?:</rect>)?')


def gradient(stops):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{s}</linearGradient>'
            '<clipPath id="frame"><rect width="1280" height="850" rx="24"/></clipPath></defs>'
            '<rect width="1280" height="850" rx="24" fill="url(#sky)"/>')


def night():
    rng = random.Random(593)
    stars = "".join(
        f'<circle class="star" cx="{rng.randint(10, 1270)}" cy="{int(rng.random() ** 1.5 * 800) + 10}" '
        f'r="{rng.choice((.8, 1.1, 1.5, 2))}" style="animation-delay:-{rng.random() * 5:.1f}s"/>'
        for _ in range(150))
    return ('<style>.star{fill:#dfe6ff;animation:tw 5s ease-in-out infinite}'
            '@keyframes tw{0%,100%{opacity:.75}50%{opacity:.15}}'
            '.comet{opacity:0;animation:fly 11s ease-in 4s infinite}'
            '@keyframes fly{0%{transform:translate(0,0);opacity:0}1%{opacity:1}'
            '8%{transform:translate(-420px,190px);opacity:0}100%{transform:translate(-420px,190px);opacity:0}}'
            '@media(prefers-reduced-motion:reduce){.star,.comet{animation:none}}</style>'
            + gradient([(0, "#070b1d"), (.6, "#141a3a"), (1, "#2c2350")])
            + f'<g clip-path="url(#frame)">{stars}'
              '<path class="comet" d="M860 40l90-41" stroke="#fff" stroke-width="2.5" stroke-linecap="round"/></g>')


def day():
    cloud = ('<path d="M0 40a22 22 0 0 1 24-22 34 34 0 0 1 64-6 26 26 0 0 1 40 14 18 18 0 0 1 4 36H20A20 20 0 0 1 0 40z" '
             'fill="#fff" opacity=".85"/>')
    clouds = "".join(
        f'<g transform="translate(0 {y}) scale({s})"><g class="cloud" style="animation-duration:{d}s;animation-delay:-{o}s">{cloud}</g></g>'
        for y, s, d, o in ((30, 1.2, 110, 45), (190, .8, 150, 20), (330, 1, 130, 95), (480, .7, 170, 60)))
    return ('<style>.cloud{animation:drift linear infinite}'
            '@keyframes drift{from{transform:translateX(-200px)}to{transform:translateX(1900px)}}'
            '@media(prefers-reduced-motion:reduce){.cloud{animation-play-state:paused}}</style>'
            + gradient([(0, "#bfe0f7"), (.65, "#e3f1fb"), (1, "#fdf0de")])
            + f'<g clip-path="url(#frame)">{clouds}</g>')


for name, sky in (("city-night.svg", night()), ("city-day.svg", day())):
    path = OUT / name
    svg, n = BG.subn(lambda _: sky, path.read_text(), count=1)
    if n != 1:
        raise SystemExit(f"{name}: background not found, the city tool's output has changed")
    path.write_text(svg)
