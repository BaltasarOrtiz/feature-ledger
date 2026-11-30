#!/usr/bin/env python3
"""Render docs/assets/feature-ledger.gif: an ASCII animation of the feature-ledger loop.

Usage:  python tools/make-banner.py [output.gif] [--png last-frame.png]

Needs Python 3.9+ and Pillow (`pip install pillow`) and any monospace font with box-drawing
glyphs (Consolas, DejaVu Sans Mono, Menlo). Set FONT=/path/to/font.ttf to override.
"""
import os
import sys
from copy import deepcopy

from PIL import Image, ImageDraw, ImageFont

COLS, ROWS = 92, 40
FONT_SIZE = 16
BG = (13, 17, 23)
PALETTE = {
    "fg": (201, 209, 217),
    "dim": (110, 118, 129),
    "green": (63, 185, 80),
    "cyan": (88, 166, 255),
    "orange": (210, 153, 34),
    "red": (248, 81, 73),
    "purple": (188, 140, 255),
    "white": (240, 246, 252),
}

FONT_CANDIDATES = [
    os.environ.get("FONT", ""),
    "C:/Windows/Fonts/consola.ttf",
    "/System/Library/Fonts/Menlo.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/dejavu/DejaVuSansMono.ttf",
]

LETTERS = {
    "F": ["#####", "#....", "####.", "#....", "#...."],
    "E": ["#####", "#....", "####.", "#....", "#####"],
    "A": [".###.", "#...#", "#####", "#...#", "#...#"],
    "T": ["#####", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", ".###."],
    "R": ["####.", "#...#", "####.", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#####"],
    "D": ["####.", "#...#", "#...#", "#...#", "####."],
    "G": [".####", "#....", "#..##", "#...#", ".####"],
    " ": ["..", "..", "..", "..", ".."],
}
TITLE = "FEATURE LEDGER"
SUBTITLE = "verbatim specs  .  commit-linked tasks  .  append-only log"
PHASES = ["0 AUTH", "1 EXPLORE", "2 ASK", "3 LEDGER", "4 DELIVER", "5 CLOSE", "6 REPORT"]
LOOP = ["RED", "GREEN", "CHECKS", "COMMIT", "LEDGER"]
SPECS = [
    ('S1.', '"Agregá un export a CSV al comando report. Que no cambie nada."'),
    ("S2.", "--format csv prints a header and one RFC 4180 line per row"),
    ("S3.", "out of scope: xlsx, streaming, the export command"),
]
TASKS = [
    ("T1", "CSV field quoting", "3f9a2c1"),
    ("T2", "wire --format csv into report", "b71d0e4"),
    ("T3", "closure: verify, probe, review, record", "e08c5a7"),
]
LOGS = [
    ("L1", "request, verbatim: Agregá un export a CSV al comando report..."),
    ("L2", "baseline: tsc 0, eslint 0, 212 passed / 0 failed"),
    ("L3", "explore: format switch at src/report/format.ts:12-30"),
    ("L4", "T1 RED 5 failed -> GREEN 5 passed  (3f9a2c1)"),
    ("L5", "T2 RED unknown format -> GREEN 219 passed  (b71d0e4)"),
    ("L6", "review: 1 blocker fixed, recheck ok.  Risk: item 3"),
]
GIT = [
    ("d66e8e7", "docs: open the csv-export feature ledger"),
    ("3f9a2c1", "feat(csv): quote fields per RFC 4180"),
    ("b71d0e4", "feat(report): serve --format csv"),
    ("e08c5a7", "docs: record csv-export, its probe and the review"),
]


def load_font():
    for path in FONT_CANDIDATES:
        if path and os.path.exists(path):
            return ImageFont.truetype(path, FONT_SIZE)
    sys.exit("no monospace font found; set FONT=/path/to/font.ttf")


class Grid:
    def __init__(self):
        self.cells = [[(" ", "fg") for _ in range(COLS)] for _ in range(ROWS)]

    def put(self, x, y, text, color="fg"):
        for i, ch in enumerate(text):
            if 0 <= x + i < COLS and 0 <= y < ROWS:
                self.cells[y][x + i] = (ch, color)


def draw_banner(g, n):
    widths = [len(LETTERS[c][0]) for c in TITLE]
    total = sum(widths) + len(TITLE) - 1
    x0 = (COLS - total) // 2
    x = x0
    for idx, ch in enumerate(TITLE):
        glyph = LETTERS[ch]
        if idx < n:
            color = "cyan" if idx < 7 else "purple"
            for row, line in enumerate(glyph):
                for col, cell in enumerate(line):
                    if cell == "#":
                        g.put(x + col, 1 + row, "\u2588", color)
        x += widths[idx] + 1


def draw_pipeline(g, phase):
    for i, label in enumerate(PHASES):
        x = 4 + i * 12
        done, active = i < phase, i == phase
        border = "green" if done else "cyan" if active else "dim"
        text = "green" if done else "white" if active else "dim"
        g.put(x, 9, "\u250c" + "\u2500" * 9 + "\u2510", border)
        g.put(x, 10, "\u2502" + label.center(9) + "\u2502", border)
        g.put(x + 1, 10, label.center(9), text)
        g.put(x, 11, "\u2514" + "\u2500" * 9 + "\u2518", border)
        if i < len(PHASES) - 1:
            g.put(x + 11, 10, "\u203a", "green" if done else "dim")


def draw_loop(g, phase, step):
    x = 4
    g.put(x, 13, "per task", "dim")
    x += 10
    for i, name in enumerate(LOOP):
        if phase < 4:
            color, dot = "dim", "\u25cb"
        elif phase > 4 or i < step:
            color, dot = "green", "\u25cf"
        elif i == step:
            color, dot = "orange", "\u25cf"
        else:
            color, dot = "dim", "\u25cb"
        g.put(x, 13, dot + " " + name, color)
        x += len(name) + 2
        if i < len(LOOP) - 1:
            g.put(x, 13, " \u2500\u2500\u25ba ", "dim")
            x += 5


def draw_panel(g, s):
    if s["phase"] < 3:
        return
    w = 88
    x0, y0 = 2, 15
    title = " odd/tasks/csv-export.md "
    g.put(x0, y0, "\u250c\u2500" + title + "\u2500" * (w - len(title) - 3) + "\u2510", "dim")
    for r in range(1, 16):
        g.put(x0, y0 + r, "\u2502", "dim")
        g.put(x0 + w - 1, y0 + r, "\u2502", "dim")
    g.put(x0, y0 + 17, "\u2514" + "\u2500" * (w - 2) + "\u2518", "dim")
    x, y = x0 + 2, y0 + 1
    g.put(x, y, "## Specs", "cyan")
    for i, (sid, text) in enumerate(SPECS):
        if i < s["specs"]:
            g.put(x, y + 1 + i, sid, "purple")
            g.put(x + 4, y + 1 + i, text, "fg")
    y += 4
    g.put(x, y, "## Tasks", "cyan")
    for i, (tid, text, sha) in enumerate(TASKS):
        if s["tasks"][i] == 0:
            box, color = "[ ]", "dim"
        elif s["tasks"][i] == 1:
            box, color = "[~]", "orange"
        else:
            box, color = "[x]", "green"
        g.put(x, y + 1 + i, box, color)
        g.put(x + 4, y + 1 + i, tid, "purple")
        g.put(x + 8, y + 1 + i, text, "fg" if s["tasks"][i] else "dim")
        if s["tasks"][i] == 2:
            g.put(x + 76, y + 1 + i, sha, "green")
        elif s["tasks"][i] == 1:
            g.put(x + 70, y + 1 + i, "working...", "orange")
    y += 4
    g.put(x, y, "## Log  (append-only)", "cyan")
    for i, (lid, text) in enumerate(LOGS):
        if i < s["log"]:
            g.put(x, y + 1 + i, lid, "purple")
            g.put(x + 4, y + 1 + i, text, "fg")


def draw_git(g, s):
    if s["phase"] < 3:
        return
    g.put(2, 33, "$ git log --oneline", "dim")
    for i, (sha, msg) in enumerate(GIT):
        if i < s["git"]:
            g.put(2, 34 + i, sha, "orange")
            g.put(10, 34 + i, msg, "fg")


def render(s, font, cw, ch):
    g = Grid()
    draw_banner(g, s["banner"])
    g.put((COLS - len(SUBTITLE)) // 2, 7, SUBTITLE[: s["sub"]], "dim")
    draw_pipeline(g, s["phase"])
    draw_loop(g, s["phase"], s["step"])
    draw_panel(g, s)
    draw_git(g, s)
    if s["review"]:
        g.put(2, 38, "review: " + ("1 blocker found" if s["review"] == 1 else "fixed once, recheck passed"),
              "red" if s["review"] == 1 else "green")
    if s["report"]:
        g.put(2, 38, "report: all checks observed.  Risk: item 3.  Push and PR wait for your word.", "green")
    img = Image.new("RGB", (COLS * cw + 16, ROWS * ch + 16), BG)
    d = ImageDraw.Draw(img)
    for y, row in enumerate(g.cells):
        for x, (c, color) in enumerate(row):
            if c != " ":
                d.text((8 + x * cw, 8 + y * ch), c, font=font, fill=PALETTE[color])
    return img


def build_palette():
    colors = [BG]
    for rgb in PALETTE.values():
        for a in (0.25, 0.5, 0.75, 1.0):
            colors.append(tuple(int(BG[i] + (rgb[i] - BG[i]) * a) for i in range(3)))
    flat = [v for c in colors for v in c]
    flat += [0] * (768 - len(flat))
    pal = Image.new("P", (1, 1))
    pal.putpalette(flat)
    return pal


def timeline():
    s = dict(banner=0, sub=0, phase=-1, step=-1, specs=0, tasks=[0, 0, 0], log=0, git=0, review=0, report=0)
    frames = []

    def emit(n=1, ms=110, **kw):
        s.update(kw)
        for _ in range(n):
            frames.append((deepcopy(s), ms))

    emit(2, 200)
    for i in range(1, len(TITLE) + 1):
        emit(1, 70, banner=i)
    for i in range(0, len(SUBTITLE) + 1, 4):
        emit(1, 40, sub=i)
    emit(1, 40, sub=len(SUBTITLE))
    for p in range(0, 3):
        emit(3, 150, phase=p)
    emit(3, 150, phase=3)
    for i in range(1, 4):
        emit(2, 150, specs=i, log=i, git=1 if i == 3 else 0)
    emit(2, 150, phase=4)
    for k in range(2):
        s["tasks"][k] = 1
        for step in range(len(LOOP)):
            emit(2, 130, step=step)
        s["tasks"][k] = 2
        emit(2, 150, step=len(LOOP), log=4 + k, git=2 + k)
        emit(1, 100, step=-1)
    emit(3, 150, phase=5, step=-1)
    s["tasks"][2] = 1
    emit(5, 160, review=1)
    emit(5, 160, review=2)
    s["tasks"][2] = 2
    emit(3, 150, log=6, git=4, review=0)
    emit(1, 4000, phase=6, report=1)
    emit(1, 4000, phase=7, report=1)
    return frames


def main():
    out = "docs/assets/feature-ledger.gif"
    png = None
    args = sys.argv[1:]
    if "--png" in args:
        png = args[args.index("--png") + 1]
        args = [a for i, a in enumerate(args) if a != "--png" and (i == 0 or args[i - 1] != "--png")]
    if args:
        out = args[0]
    font = load_font()
    cw = int(round(font.getlength("M")))
    ch = FONT_SIZE + 4
    pal = build_palette()
    frames, durations = [], []
    for state, ms in timeline():
        img = render(state, font, cw, ch).quantize(palette=pal, dither=Image.Dither.NONE)
        frames.append(img)
        durations.append(ms)
    if png:
        render(timeline()[-1][0], font, cw, ch).save(png)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=durations, loop=0, disposal=1)
    print(f"wrote {out}: {len(frames)} frames, {os.path.getsize(out) // 1024} KiB")


if __name__ == "__main__":
    main()
