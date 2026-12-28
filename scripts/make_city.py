"""Writes assets/city.json: window patterns for each contribution level."""
import json
import random
from pathlib import Path

W = 10  # three windows per wall, two pixels wide each
SLOTS = (0b0110000000, 0b0000110000, 0b0000000110)


def wall(seed, lit):
    rng = random.Random(seed)
    rows = []
    for _ in range(12):
        row = sum(s for s in SLOTS if rng.random() < lit)
        rows += [0, row, row, 0]
    return rows


def panel(bg, fg, bitmap):
    return {"backgroundColor": bg, "foregroundColor": fg, "width": W, "bitmap": bitmap}


ROOF = [0, 0, 0, 0b0001111000, 0b0001111000, 0b0001111000, 0b0001111000, 0, 0, 0]


def level(n, top, roof, left, right, glow, lit):
    blank = [0] * 4
    return {
        "top": panel(top, roof, ROOF if n else [0] * 10),
        "left": panel(left, glow, wall(n * 2, lit) if n else blank),
        "right": panel(right, glow, wall(n * 2 + 1, lit) if n else blank),
    }


night = {
    "type": "bitmap", "fileName": "city-night.svg", "growingAnimation": True,
    "backgroundColor": "#0b1026", "foregroundColor": "#e8ebff",
    "strongColor": "#ffd166", "weakColor": "#8f9ac4", "radarColor": "#5ef1d0",
    "contribPatterns": [
        level(0, "#1a2342", "#1a2342", "#121932", "#0e142a", "#121932", 0),
        level(1, "#34406f", "#46548a", "#242e56", "#1b2344", "#e0a84a", .45),
        level(2, "#3f4c85", "#5666a8", "#2b3766", "#202a50", "#f2b84f", .6),
        level(3, "#4d5ba0", "#6f80c9", "#344178", "#26315d", "#ffc95c", .75),
        level(4, "#6474c4", "#5ef1d0", "#3e4c8c", "#2d396b", "#ffe08a", .9),
    ],
}
day = {
    "type": "bitmap", "fileName": "city-day.svg", "growingAnimation": True,
    "backgroundColor": "#e3f1fb", "foregroundColor": "#1f2d3d",
    "strongColor": "#b9501f", "weakColor": "#52657a", "radarColor": "#0f766e",
    "contribPatterns": [
        level(0, "#c3dcc0", "#c3dcc0", "#a9c6a7", "#98b897", "#a9c6a7", 0),
        level(1, "#fbe9d2", "#e8cda9", "#f0d3ae", "#dcb98f", "#6d8ba6", .9),
        level(2, "#f8d3ac", "#e2ac78", "#ecb482", "#d59661", "#587a99", .9),
        level(3, "#f3b283", "#d68550", "#e08f58", "#c47440", "#f7e6cf", .9),
        level(4, "#e88a57", "#0f766e", "#c9622f", "#a84c20", "#ffe9c9", .9),
    ],
}
Path("assets/city.json").write_text(json.dumps([night, day], indent=1) + "\n")
