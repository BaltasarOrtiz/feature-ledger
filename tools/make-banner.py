#!/usr/bin/env python3
"""Render docs/assets/feature-ledger.gif: a minimal monochrome animation of the feature-ledger loop.

Usage:  python tools/make-banner.py [output.gif] [--png last-frame.png]
        python tools/make-banner.py --light      # black on white instead of white on black

Needs Python 3.9+, Pillow (`pip install pillow`) and any monospace font (Consolas, DejaVu Sans Mono,
Menlo). Set FONT=/path/to/font.ttf to override.
"""
import os
import sys
from copy import deepcopy

from PIL import Image, ImageDraw, ImageFont

COLS, ROWS = 66, 22
FONT_SIZE = 16
PAD_X, PAD_Y = 28, 22

FONT_CANDIDATES = [
    os.environ.get("FONT", ""),
    "C:/Windows/Fonts/consola.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/dejavu/DejaVuSansMono.ttf",
]

TITLE = "feature-ledger"
TAGLINE = "specs quoted. tasks traced. log appended."
PHASES = ["authorize", "explore", "ask", "ledger", "deliver", "close", "report"]
TASKS = [("T1", "csv field quoting", "3f9a2c1"), ("T2", "wire --format csv", "b71d0e4"), ("T3", "close", "e08c5a7")]
NOW = [
    "intent is explicit, so the work may start",
    "reference mapped, baseline measured",
    "one scope question, answer quoted verbatim",
    "ledger opened: specs quoted, tasks listed",
    "per task: red, green, checks, commit, update the ledger",
    "verify, probe, independent review, one fix batch",
    "observed results, risk line, next step",
]
LOGS = [
    "L1 request, verbatim",
    "L2 baseline 212 passed",
    "L3 T1 red 5, green 5",
    "L4 T2 red 1, green 219",
    "L5 review, 1 fix, recheck",
]


def theme(light):
    if light:
        return (255, 255, 255), {"hi": (0, 0, 0), "mid": (110, 110, 110), "lo": (200, 200, 200)}
    return (0, 0, 0), {"hi": (255, 255, 255), "mid": (150, 150, 150), "lo": (70, 70, 70)}


def load_font():
    for path in FONT_CANDIDATES:
        if path and os.path.exists(path):
            return ImageFont.truetype(path, FONT_SIZE)
    sys.exit("no monospace font found; set FONT=/path/to/font.ttf")


class Grid:
    def __init__(self):
        self.cells = [[(" ", "lo") for _ in range(COLS)] for _ in range(ROWS)]

    def put(self, x, y, text, tone="hi"):
        for i, ch in enumerate(text):
            if 0 <= x + i < COLS and 0 <= y < ROWS:
                self.cells[y][x + i] = (ch, tone)


def draw(s):
    g = Grid()
    g.put(2, 1, TITLE[: s["title"]], "hi")
    g.put(2, 2, "\u2500" * len(TITLE), "lo")
    g.put(2, 3, TAGLINE[: s["tag"]], "mid")

    x = 2
    for i, name in enumerate(PHASES):
        tone = "mid" if i < s["phase"] else "hi" if i == s["phase"] else "lo"
        g.put(x, 6, name, tone)
        if i == s["phase"]:
            g.put(x, 7, "\u2500" * len(name), "hi")
        x += len(name)
        if i < len(PHASES) - 1:
            g.put(x + 1, 6, "\u203a", "lo")
            x += 3

    if 0 <= s["phase"] < len(PHASES):
        g.put(2, 9, NOW[s["phase"]], "mid")

    if s["phase"] >= 3:
        g.put(2, 11, "specs", "mid")
        g.put(10, 11, "S1  S2  S3"[: s["specs"] * 4 - 2] if s["specs"] else "", "hi")
        g.put(2, 12, "tasks", "mid")
        for i, (tid, text, sha) in enumerate(TASKS):
            st = s["tasks"][i]
            box = "[x]" if st == 2 else "[\u00b7]" if st == 1 else "[ ]"
            g.put(10, 12 + i, f"{box} {tid}  {text}", "hi" if st else "lo")
            if st == 2:
                g.put(46, 12 + i, sha, "mid")
        g.put(2, 16, "log", "mid")
        for i in range(s["log"]):
            g.put(10, 16 + i, LOGS[i], "hi" if i == s["log"] - 1 else "mid")
    return g


def render(s, font, cw, ch, bg, tones):
    g = draw(s)
    img = Image.new("RGB", (COLS * cw + PAD_X * 2, ROWS * ch + PAD_Y * 2), bg)
    d = ImageDraw.Draw(img)
    for y, row in enumerate(g.cells):
        for x, (c, tone) in enumerate(row):
            if c != " ":
                d.text((PAD_X + x * cw, PAD_Y + y * ch), c, font=font, fill=tones[tone])
    return img


def build_palette(bg, tones):
    colors = [bg]
    for rgb in tones.values():
        for a in (0.2, 0.4, 0.6, 0.8, 1.0):
            colors.append(tuple(int(bg[i] + (rgb[i] - bg[i]) * a) for i in range(3)))
    flat = [v for c in colors for v in c]
    flat += [0] * (768 - len(flat))
    pal = Image.new("P", (1, 1))
    pal.putpalette(flat)
    return pal


def timeline():
    s = dict(title=0, tag=0, phase=-1, specs=0, tasks=[0, 0, 0], log=0)
    frames = []

    def emit(n=1, ms=110, **kw):
        s.update(kw)
        for _ in range(n):
            frames.append((deepcopy(s), ms))

    emit(2, 250)
    for i in range(1, len(TITLE) + 1):
        emit(1, 55, title=i)
    for i in range(0, len(TAGLINE) + 1, 3):
        emit(1, 35, tag=i)
    emit(1, 300, tag=len(TAGLINE))
    for p in range(0, 4):
        emit(1, 380, phase=p)
    for i in range(1, 4):
        emit(1, 170, specs=i)
    emit(1, 250, log=1)
    emit(1, 400, log=2)
    emit(1, 380, phase=4)
    for k in range(2):
        s["tasks"][k] = 1
        emit(1, 450)
        s["tasks"][k] = 2
        emit(1, 300, log=3 + k)
    emit(1, 380, phase=5)
    s["tasks"][2] = 1
    emit(1, 450)
    s["tasks"][2] = 2
    emit(1, 300, log=5)
    emit(1, 380, phase=6)
    emit(1, 3500, phase=7)
    return frames


def main():
    args = sys.argv[1:]
    light = "--light" in args
    args = [a for a in args if a != "--light"]
    png = None
    if "--png" in args:
        i = args.index("--png")
        png = args[i + 1]
        del args[i : i + 2]
    out = args[0] if args else "docs/assets/feature-ledger.gif"

    bg, tones = theme(light)
    font = load_font()
    cw, ch = int(round(font.getlength("M"))), FONT_SIZE + 5
    pal = build_palette(bg, tones)
    states = timeline()
    frames = [render(st, font, cw, ch, bg, tones).quantize(palette=pal, dither=Image.Dither.NONE) for st, _ in states]
    durations = [ms for _, ms in states]
    if png:
        render(states[-1][0], font, cw, ch, bg, tones).save(png)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0, disposal=1)
    print(f"wrote {out}: {len(frames)} frames, {os.path.getsize(out) // 1024} KiB")


if __name__ == "__main__":
    main()
