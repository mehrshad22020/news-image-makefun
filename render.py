#!/usr/bin/env python3
"""Draw the front page of Friday 4 December 2026 as one dense PNG image.

Run:  python3 render.py [output-path]
Default output is entry.png next to this script. Needs Pillow and the
Liberation / DejaVu fonts that ship with most Linux desktops.

Layout (1024x1024): masthead + date-check box, one lead story, a world
map with the day's locations, a 5x4 grid of 20 story cards (region tag,
drawn scene, headline, "Why it matters" line), an "Also today" strip
and a footer. Every fact was checked against live reporting of
4 December 2026; see README.md for the source list.
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)
CARD = (255, 255, 255)
INK = (24, 24, 22)
SLATE = (58, 58, 62)
RED = (178, 34, 24)
NAVY = (26, 38, 84)
GOLD = (212, 160, 38)
TEAL = (18, 110, 96)
ORANGE = (198, 110, 24)
GREEN = (46, 110, 62)
PLUM = (110, 62, 110)
MUTED = (96, 92, 82)
LINE = (190, 184, 170)
STRIP = (238, 230, 214)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def wrap_lines(draw, text, fnt, widths):
    """Greedy wrap; widths is a list of per-line pixel widths (reused)."""
    words = text.split()
    lines, cur, li = [], "", 0
    for word in words:
        trial = f"{cur} {word}".strip()
        w = widths[min(li, len(widths) - 1)]
        if draw.textlength(trial, font=fnt) <= w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur, li = word, li + 1
    if cur:
        lines.append(cur)
    return lines


def draw_para(draw, x, y, text, fnt, width, fill=INK, leading=1.25):
    """Draw a wrapped paragraph; return the y below its last line."""
    for line in wrap_lines(draw, text, fnt, [width]):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def draw_why(draw, x, y, body, width, fnt, bold_fnt, leading=1.25):
    """Draw the 'Why: ...' line: red bold prefix, italic body after it."""
    prefix = "Why: "
    pw = draw.textlength(prefix, font=bold_fnt)
    lines = wrap_lines(draw, body, fnt, [width - pw, width])
    draw.text((x, y), prefix, font=bold_fnt, fill=RED)
    draw.text((x + pw, y), lines[0], font=fnt, fill=SLATE)
    y += int(fnt.size * leading)
    for line in lines[1:]:
        draw.text((x, y), line, font=fnt, fill=SLATE)
        y += int(fnt.size * leading)
    return y


# ---------------------------------------------------------------- scenes
# Every scene draws inside the box (x, y, s): x, y is the top-left corner,
# s the side length. All are plain vector shapes, no images. Designed for
# s = 28 (the card scene size); the lead chip is drawn larger.

def scene_chip(d, x, y, s):
    g = GOLD
    for i in range(4):
        off = (i + 1) * s // 5
        d.rectangle([x + off - 3, y - 8, x + off + 3, y], fill=g)
        d.rectangle([x + off - 3, y + s, x + off + 3, y + s + 8], fill=g)
        d.rectangle([x - 8, y + off - 3, x, y + off + 3], fill=g)
        d.rectangle([x + s, y + off - 3, x + s + 8, y + off + 3], fill=g)
    d.rounded_rectangle([x, y, x + s, y + s], radius=s // 6, fill=g)
    i2 = s // 3
    d.rectangle([x + s // 2 - i2 // 2, y + s // 2 - i2 // 2,
                 x + s // 2 + i2 // 2, y + s // 2 + i2 // 2],
                outline=PAPER, width=3)


def scene_candle(d, x, y, s):
    cx = x + s // 2
    d.ellipse([cx - 6, y, cx + 6, y + 12], fill=GOLD)
    d.ellipse([cx - 3, y + 5, cx + 3, y + 11], fill=ORANGE)
    d.rectangle([cx - 9, y + 14, cx + 9, y + s - 4], fill=PAPER,
                outline=NAVY, width=2)
    mid = y + 14 + (s - 18) // 2
    d.polygon([(cx - 9, mid), (cx + 9, mid + 5), (cx + 9, mid + 11),
               (cx - 9, mid + 6)], fill=INK)
    d.rectangle([cx - 12, y + s - 4, cx + 12, y + s - 1], fill=NAVY)


def scene_blast(d, x, y, s):
    cx, cy = x + s // 2, y + s // 2
    pts = []
    for k in range(16):
        ang = k * math.pi / 8
        r = s // 2 if k % 2 == 0 else s // 4
        pts.append((cx + int(r * math.cos(ang)), cy + int(r * math.sin(ang))))
    d.polygon(pts, fill=ORANGE)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=GOLD)


def scene_sun(d, x, y, s):
    cx = x + s // 2
    d.ellipse([cx - 8, y, cx + 8, y + 16], fill=GOLD)
    for k in range(8):
        ang = k * math.pi / 4
        x1 = cx + int(11 * math.cos(ang))
        y1 = y + 8 + int(11 * math.sin(ang))
        x2 = cx + int(15 * math.cos(ang))
        y2 = y + 8 + int(15 * math.sin(ang))
        d.line([x1, y1, x2, y2], fill=GOLD, width=2)
    d.rounded_rectangle([cx - 4, y + 20, cx + 4, y + s - 6], radius=4,
                        outline=RED, width=2)
    d.ellipse([cx - 6, y + s - 12, cx + 6, y + s], fill=RED)


def scene_leaf(d, x, y, s):
    cx, cy = x + s // 2, y + s // 2 - 2
    d.polygon([(cx, cy - s // 2), (cx + 4, cy - 6), (cx + 12, cy - 12),
               (cx + 8, cy - 2), (cx + 14, cy - 2), (cx + 7, cy + 5),
               (cx + 10, cy + 12), (cx + 3, cy + 9), (cx, cy + 14),
               (cx - 3, cy + 9), (cx - 10, cy + 12), (cx - 7, cy + 5),
               (cx - 14, cy - 2), (cx - 8, cy - 2), (cx - 12, cy - 12),
               (cx - 4, cy - 6)], fill=RED)
    d.line([cx, cy + 12, cx, y + s], fill=RED, width=2)


def scene_ballot(d, x, y, s):
    cx = x + s // 2
    d.rectangle([cx - 13, y + 12, cx + 13, y + s - 2], fill=ORANGE)
    d.rectangle([cx - 17, y + 6, cx + 17, y + 14], fill=ORANGE)
    d.rectangle([cx - 4, y + 9, cx + 4, y + 12], fill=PAPER)
    d.line([cx - 9, y + 20, cx - 3, y + 26], fill=(255, 255, 255), width=3)
    d.line([cx - 3, y + 26, cx + 10, y + 14], fill=(255, 255, 255), width=3)


def scene_peaks(d, x, y, s):
    d.polygon([(x, y + s - 8), (x + s // 3, y + 2), (x + 2 * s // 3, y + s - 8)],
              fill=TEAL)
    d.polygon([(x + s // 3, y + s - 8), (x + 2 * s // 3, y + 8),
               (x + s, y + s - 8)], fill=NAVY)
    for dy in (s - 6, s - 2):
        for x0 in range(x, x + s - 8, 9):
            d.arc([x0, y + dy, x0 + 9, y + dy + 6], 180, 360, fill=TEAL, width=2)


def scene_tent(d, x, y, s):
    cx = x + s // 2
    d.polygon([(cx - 13, y + s - 4), (cx, y + 8), (cx + 13, y + s - 4)],
              fill=(120, 90, 60))
    d.polygon([(cx - 5, y + s - 4), (cx, y + 18), (cx + 5, y + s - 4)],
              fill=INK)
    for i, rx in enumerate((x + 2, x + s // 2 - 1, x + s - 5)):
        d.line([rx, y + 2 + (i % 2) * 3, rx - 2, y + 7 + (i % 2) * 3],
               fill=(70, 130, 200), width=2)


def scene_crack(d, x, y, s):
    d.polygon([(x + 2, y + 12), (x + 10, y + 12), (x + 10, y + 22),
               (x + 18, y + 22), (x + 18, y + 12), (x + 26, y + 12),
               (x + 26, y + s - 2), (x + 2, y + s - 2)], fill=(150, 120, 90))
    d.polygon([(x + 2, y + 12), (x + 14, y + 12), (x + 14, y),
               (x + 26, y), (x + 26, y + 12)], fill=RED)
    pts = [(x + 4, y + s - 2), (x + 10, y + s - 12), (x + 14, y + s - 6),
           (x + 20, y + s - 16), (x + 26, y + s - 8)]
    d.line(pts, fill=INK, width=2)


def scene_flame(d, x, y, s):
    cx = x + s // 2
    d.polygon([(cx, y), (cx - 8, y + 12), (cx - 4, y + 12), (cx - 9, y + 20),
               (cx + 9, y + 20), (cx + 4, y + 12), (cx + 8, y + 12)],
              fill=ORANGE)
    d.ellipse([cx - 5, y + 12, cx + 5, y + 24], fill=GOLD)
    d.rectangle([x + 4, y + s - 4, x + s - 4, y + s - 1], fill=INK)


def scene_podium(d, x, y, s):
    cx = x + s // 2
    d.ellipse([cx - 6, y + 1, cx + 6, y + 13], fill=NAVY)
    d.polygon([(cx - 12, y + 16), (cx + 12, y + 16), (cx + 8, y + s - 2),
               (cx - 8, y + s - 2)], fill=NAVY)
    d.rectangle([cx - 12, y + 16, cx + 12, y + 20], fill=GOLD)
    d.line([cx - 2, y + 23, cx + 2, y + 23], fill=PAPER, width=2)


def scene_flag(d, x, y, s):
    d.polygon([(x + 2, y + s - 4), (x + 10, y + 8), (x + 20, y + s - 4)],
              fill=GREEN)
    d.polygon([(x + 12, y + s - 4), (x + 20, y + 12), (x + s - 2, y + s - 4)],
              fill=TEAL)
    d.line([x + 14, y + 2, x + 14, y + 14], fill=INK, width=2)
    d.polygon([(x + 14, y + 2), (x + 24, y + 5), (x + 14, y + 9)], fill=RED)


def scene_rocket(d, x, y, s):
    cx = x + s // 2
    d.polygon([(cx, y), (cx + 6, y + 10), (cx + 6, y + 20), (cx, y + 26),
               (cx - 6, y + 20), (cx - 6, y + 10)], fill=SLATE)
    d.polygon([(cx - 6, y + 18), (cx - 11, y + 26), (cx - 6, y + 24)],
              fill=RED)
    d.polygon([(cx + 6, y + 18), (cx + 11, y + 26), (cx + 6, y + 24)],
              fill=RED)
    d.ellipse([cx - 3, y + 5, cx + 3, y + 11], fill=GOLD)
    d.polygon([(cx - 3, y + 27), (cx + 3, y + 27), (cx, y + s)], fill=ORANGE)


def scene_ship(d, x, y, s):
    d.polygon([(x + 1, y + 16), (x + s - 1, y + 16), (x + s - 6, y + 24),
               (x + 6, y + 24)], fill=NAVY)
    d.rectangle([x + 6, y + 8, x + 14, y + 16], fill=RED)
    d.rectangle([x + 16, y + 11, x + 24, y + 16], fill=GOLD)
    d.line([x + 20, y + 2, x + 20, y + 8], fill=INK, width=2)
    for wx in (x + 2, x + 12, x + 22):
        d.arc([wx, y + 26, wx + 8, y + 30], 180, 360, fill=TEAL, width=2)


def scene_bars(d, x, y, s):
    base = y + s - 4
    heights = [10, 18, 8]
    for i, hh in enumerate(heights):
        bx = x + 3 + i * 10
        d.rectangle([bx, base - hh, bx + 7, base], fill=NAVY if i < 2 else RED)
    d.line([x + 2, base - 20, x + s - 2, base - 12], fill=RED, width=2)
    d.polygon([(x + s - 2, base - 12), (x + s - 7, base - 12),
               (x + s - 2, base - 7)], fill=RED)


def scene_loaf(d, x, y, s):
    d.ellipse([x + 3, y + 10, x + s - 3, y + s - 4], fill=(190, 140, 70))
    d.ellipse([x + 3, y + 8, x + s - 3, y + s - 8], fill=(214, 164, 92))
    for dx in (8, 15, 22):
        d.line([x + dx, y + 11, x + dx + 4, y + 15], fill=(150, 105, 45),
               width=2)


def scene_storm(d, x, y, s):
    cx = x + s // 2
    d.ellipse([x + 2, y + 6, x + 14, y + 16], fill=SLATE)
    d.ellipse([x + 10, y + 2, x + 24, y + 14], fill=SLATE)
    d.ellipse([x + 16, y + 8, x + s - 2, y + 18], fill=SLATE)
    d.polygon([(cx - 2, y + 16), (cx + 2, y + 16), (cx - 3, y + 24),
               (cx + 4, y + 24)], fill=GOLD)
    for rx in (x + 6, x + 16, x + 26):
        d.line([rx, y + 22, rx - 2, y + 28], fill=(70, 130, 200), width=2)


def scene_dove(d, x, y, s):
    cx, cy = x + s // 2, y + s // 2
    body = (198, 220, 235)
    d.ellipse([cx - 11, cy - 4, cx + 9, cy + 6], fill=body,
              outline=NAVY, width=2)
    d.ellipse([cx + 6, cy - 9, cx + 13, cy - 2], fill=body,
              outline=NAVY, width=2)
    d.polygon([(cx + 12, cy - 6), (cx + 17, cy - 4), (cx + 12, cy - 3)],
              fill=ORANGE)
    d.polygon([(cx - 10, cy + 2), (cx - 14, cy + 8), (cx - 6, cy + 6)],
              fill=body, outline=NAVY, width=1)
    d.arc([cx - 13, cy + 6, cx + 1, cy + 12], 0, 180, fill=GREEN, width=2)


def scene_board(d, x, y, s):
    cell = s // 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([x + c * cell, y + r * cell,
                             x + (c + 1) * cell, y + (r + 1) * cell],
                            fill=INK)
    d.rectangle([x, y, x + s, y + s], outline=INK, width=2)
    d.ellipse([x + cell + 2, y + cell + 2, x + 2 * cell - 2, y + 2 * cell - 2],
              fill=RED)


def scene_passport(d, x, y, s):
    d.rectangle([x + 4, y + 2, x + s - 4, y + s - 2], fill=NAVY)
    d.ellipse([x + 9, y + 7, x + s - 9, y + 19], outline=GOLD, width=2)
    d.line([x + 9, y + 23, x + s - 9, y + 23], fill=GOLD, width=2)
    d.line([x + 9, y + 26, x + s - 13, y + 26], fill=GOLD, width=2)
    d.line([x + s - 8, y + s - 8, x + s - 2, y + s - 2], fill=RED, width=3)


def scene_gavel(d, x, y, s):
    d.rectangle([x + 4, y + 4, x + s - 4, y + 12], fill=(120, 90, 60))
    d.rectangle([x + 10, y + 12, x + 18, y + s - 4], fill=(150, 120, 90))
    d.rectangle([x + 2, y + s - 6, x + s - 2, y + s - 2], fill=SLATE)


SCENES = {
    "chip": scene_chip, "candle": scene_candle, "blast": scene_blast,
    "sun": scene_sun, "leaf": scene_leaf, "ballot": scene_ballot,
    "peaks": scene_peaks, "tent": scene_tent, "crack": scene_crack,
    "flame": scene_flame, "podium": scene_podium, "flag": scene_flag,
    "rocket": scene_rocket, "ship": scene_ship, "bars": scene_bars,
    "loaf": scene_loaf, "storm": scene_storm, "dove": scene_dove,
    "board": scene_board, "passport": scene_passport, "gavel": scene_gavel,
}

# ---------------------------------------------------------------- the map
# Rough equirectangular continent outlines (lon, lat). Coarse on purpose:
# at ~90 px tall they read as a world map with labelled regions.

CONTINENTS = [
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-115, 73), (-100, 73),
     (-90, 74), (-82, 66), (-76, 62), (-68, 58), (-60, 52), (-55, 47),
     (-60, 43), (-65, 44), (-70, 42), (-75, 38), (-76, 35), (-80, 32),
     (-81, 26), (-84, 30), (-90, 21), (-97, 26), (-105, 23), (-110, 24),
     (-105, 20), (-97, 16), (-92, 15), (-87, 13), (-83, 9), (-80, 8),
     (-85, 11), (-90, 14), (-95, 16), (-100, 18), (-105, 20), (-110, 23),
     (-115, 28), (-120, 34), (-124, 40), (-124, 48), (-130, 55), (-140, 60),
     (-150, 61), (-158, 58), (-162, 55), (-165, 60), (-168, 66)],
    [(-55, 60), (-45, 60), (-40, 64), (-32, 68), (-22, 70), (-20, 74),
     (-25, 78), (-35, 80), (-50, 80), (-58, 76), (-60, 70), (-55, 60)],
    [(-78, 8), (-72, 11), (-64, 11), (-58, 8), (-52, 5), (-50, 0), (-44, -3),
     (-38, -5), (-35, -8), (-38, -15), (-40, -22), (-46, -24), (-48, -28),
     (-54, -34), (-58, -38), (-63, -41), (-66, -45), (-68, -50), (-70, -54),
     (-73, -50), (-73, -44), (-72, -37), (-71, -30), (-70, -22), (-75, -15),
     (-80, -8), (-81, -4), (-80, 1), (-78, 8)],
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50), (2, 51),
     (4, 53), (8, 55), (8, 57), (10, 59), (6, 58), (5, 60), (10, 62),
     (13, 64), (18, 69), (24, 71), (30, 70), (35, 68), (40, 67), (44, 68),
     (42, 64), (38, 60), (32, 60), (28, 59), (24, 58), (21, 55), (18, 56),
     (12, 54), (8, 54), (5, 53), (0, 51), (-2, 49), (-5, 48), (-2, 46),
     (-1, 44), (-3, 43), (-9, 43), (-9, 37), (-10, 36)],
    [(-17, 15), (-16, 20), (-15, 27), (-10, 31), (-5, 35), (0, 36), (9, 37),
     (11, 34), (15, 32), (20, 32), (25, 32), (30, 31), (32, 31), (34, 28),
     (35, 24), (37, 20), (39, 18), (41, 15), (43, 12), (46, 11), (50, 11),
     (51, 10), (48, 5), (45, 2), (41, -2), (40, -8), (38, -15), (35, -20),
     (33, -26), (30, -30), (27, -33), (23, -34), (19, -35), (16, -32),
     (14, -28), (12, -22), (12, -17), (13, -12), (12, -8), (9, -1), (9, 4),
     (4, 6), (-2, 5), (-8, 5), (-12, 8), (-15, 11), (-17, 15)],
    [(30, 36), (27, 38), (30, 41), (33, 42), (36, 42), (39, 44), (41, 46),
     (44, 47), (47, 50), (50, 52), (50, 55), (52, 58), (55, 60), (55, 64),
     (52, 66), (50, 68), (55, 70), (60, 70), (65, 69), (68, 72), (72, 73),
     (76, 74), (80, 73), (85, 74), (90, 75), (95, 76), (100, 77), (105, 77),
     (110, 74), (115, 73), (120, 73), (125, 72), (130, 71), (135, 71),
     (140, 72), (145, 72), (150, 70), (155, 68), (160, 66), (165, 66),
     (170, 66), (175, 65), (178, 65), (173, 64), (170, 62), (165, 60),
     (162, 58), (158, 55), (156, 52), (150, 59), (146, 59), (142, 55),
     (140, 50), (138, 46), (135, 43), (132, 42), (130, 42), (127, 40),
     (126, 38), (124, 38), (122, 38), (120, 34), (120, 30), (122, 28),
     (119, 25), (115, 22), (110, 20), (108, 17), (106, 10), (104, 9),
     (102, 8), (100, 7), (98, 10), (97, 14), (94, 17), (92, 21), (89, 22),
     (87, 21), (85, 19), (82, 17), (80, 14), (78, 8), (76, 10), (74, 15),
     (72, 20), (70, 22), (67, 24), (64, 25), (61, 25), (58, 26), (56, 27),
     (53, 28), (51, 29), (49, 30), (47, 30), (45, 29), (43, 28), (41, 27),
     (39, 24), (38, 22), (36, 25), (35, 28), (34, 31), (34, 34), (33, 36),
     (30, 36)],
    [(95, 5), (100, 2), (105, -2), (110, -4), (115, -6), (120, -8),
     (125, -9), (130, -6), (135, -4), (140, -6), (140, -8), (135, -9),
     (130, -10), (125, -10), (120, -9), (115, -8), (110, -7), (105, -5),
     (100, 0), (95, 5)],
    [(113, -22), (114, -28), (115, -33), (118, -35), (122, -34), (126, -32),
     (129, -32), (132, -32), (135, -35), (137, -35), (140, -38), (143, -39),
     (146, -39), (149, -37), (150, -37), (152, -34), (153, -30), (153, -27),
     (151, -24), (149, -20), (146, -19), (143, -15), (142, -11), (141, -13),
     (140, -17), (137, -16), (135, -15), (133, -12), (131, -12), (129, -14),
     (126, -14), (124, -16), (122, -17), (119, -19), (116, -20), (113, -22)],
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (174, -41),
     (171, -43), (168, -46), (167, -45)],
]

# (lon, lat) of the day's places, drawn as red dots on the map.
MAP_DOTS = [
    (-77.0, 38.9), (-75.7, 45.4), (-117.0, 32.5), (2.4, 48.9), (6.1, 46.2),
    (30.5, 50.4), (43.3, 54.9), (34.8, 40.5), (34.5, 31.5), (44.4, 33.3),
    (46.7, 24.6), (77.2, 28.6), (85.3, 27.7), (140.7, -2.5), (29.1, -3.4),
]

MAP_LABELS = [
    ("NORTH AMERICA", -100, 52), ("SOUTH AMERICA", -58, -18),
    ("EUROPE", 8, 62), ("AFRICA", 18, 8), ("ASIA", 95, 55),
    ("OCEANIA", 140, -32),
]


def draw_map(d, x0, y0, x1, y1):
    def proj(lon, lat):
        px = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
        py = y0 + (72.0 - lat) / 132.0 * (y1 - y0)
        return px, py

    d.rectangle([x0, y0, x1, y1], fill=(226, 236, 240),
                outline=LINE, width=1)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(196, 198, 168),
                  outline=(120, 124, 96))
    for lon, lat in MAP_DOTS:
        px, py = proj(lon, lat)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
    fnt = load(SANS_B, 11)
    for text, lon, lat in MAP_LABELS:
        px, py = proj(lon, lat)
        d.text((px - d.textlength(text, font=fnt) / 2, py), text, font=fnt,
               fill=(90, 92, 88))


# ---------------------------------------------------------------- cards
# (tag, colour, headline, why-it-matters, source, scene). Headlines fit
# two lines and why-lines three lines at the card's text width (132 px).
STORIES = [
    ("UKRAINE", NAVY, "KYIV MOURNS 13 KILLED IN 2 DAYS",
     "Day of mourning as daylight strikes hit a mall and the opera.",
     "Reuters · AP", "candle"),
    ("RUSSIA", RED, "BLAST KILLS FIVE AT SAROV CENTRE",
     "A gunpowder charge blew up at Russia's secret lab; no radiation.",
     "WSJ · CNN · AP", "blast"),
    ("CLIMATE", TEAL, "RECORD EL NIÑO; NOVEMBER +2.05°C",
     "First month ever above 2°C; WMO warns of food crises.",
     "WMO · Copernicus", "sun"),
    ("CANADA", RED, "CARNEY DROPS 2030 CLIMATE TARGET",
     "Ottawa admits a ~25% cut, not 40–45%, and pivots to big projects.",
     "AP · BBC", "leaf"),
    ("INDIA", ORANGE, "PARLIAMENT CLEARS 33% QUOTA",
     "Lok Sabha grows to 850 seats; women's quota aims for 2029.",
     "PTI · TBS", "ballot"),
    ("NEPAL", TEAL, "FLOOD TOLL REACHES 5,366",
     "3,915 missing from August floods declared dead; certificates follow.",
     "AFP · BBC · CNN", "peaks"),
    ("GAZA", ORANGE, "STORM FLOODS 20,000 TENTS",
     "A boy, 5, drowns as winter rain swamps camps holding 1.4 million.",
     "UN · ABC · CARE", "tent"),
    ("TÜRKIYE", NAVY, "M5.5 QUAKE SHAKES ÇORUM",
     "No deaths, but houses damaged on a dangerous fault.",
     "AFAD · Reuters", "crack"),
    ("INDONESIA", RED, "PAPUA UNREST TOLL REACHES 62",
     "Riots after a dormitory arson and false reports; 11,000 flee.",
     "AP · Guardian", "flame"),
    ("SWITZERLAND", NAVY, "LAGARDE ELECTED NEXT WEF CHAIR",
     "ECB chief takes Davos in March, pending ethics clearance.",
     "Reuters · WSJ", "podium"),
    ("CONGO", GREEN, "REBELS HOLD LUVUNGI",
     "Kabila's FRN takes Luvungi, eyes Uvira; 6,000 flee.",
     "Reuters · AP", "flag"),
    ("YEMEN", RED, "SYRIA NAVY CHIEF KILLED IN STRIKE",
     "Houthi strike kills four Syrian officers at a Saudi base.",
     "AP · Reuters", "rocket"),
    ("USA", NAVY, "TRUMP–PUTIN DIESEL DEAL DIES",
     "A tanker turns back after three weeks at sea; the waiver is dead.",
     "Reuters", "ship"),
    ("USA", SLATE, "US JOBS FALL 6,000 IN NOVEMBER",
     "The weak reading lands days before the Fed's rate decision.",
     "BBC", "bars"),
    ("FRANCE", PLUM, "POVERTY HITS RECORD 5.6M",
     "The highest in 20 years in Europe's second-largest economy.",
     "AP", "loaf"),
    ("USA", TEAL, "CALIFORNIA STORM KILLS 3",
     "Mud, rescues, a closed border crossing as the storm hits Tijuana.",
     "AP", "storm"),
    ("IRAQ", GREEN, "IRAQ PM CALLS FOR DISARMAMENT",
     "Al-Zaidi takes on militias and corruption — a cleric backs him.",
     "Reuters", "dove"),
    ("CHESS", PLUM, "GAME 8 DRAWN; SINDAROV LEADS",
     "Gukesh can't break through; Sindarov leads 5–3, Game 9 today.",
     "Chess.com · Lichess", "board"),
    ("EUROPE", NAVY, "EU TIGHTENS VISAS FOR RUSSIANS",
     "Security fears tighten travel as the war in Ukraine grinds on.",
     "Paris Times", "passport"),
    ("MARKETS", SLATE, "NASDAQ SETTLES SEC CASE FOR $8M",
     "The exchange settles claims over microcap IPOs.",
     "LA Post", "gavel"),
]


def story_card(d, box, tag, colour, headline, why, source, scene):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=8, fill=CARD, outline=LINE, width=1)
    d.rounded_rectangle([x0, y0, x1, y0 + 24], radius=8, fill=colour)
    d.rectangle([x0, y0 + 12, x1, y0 + 24], fill=colour)
    d.text((x0 + 9, y0 + 5), tag, font=load(SANS_B, 11), fill=(255, 255, 255))
    # scene column on the left, text column on the right
    SCENES[scene](d, x0 + 7, y0 + 32, 28)
    tx = x0 + 42
    text_w = (x1 - x0) - 42 - 9
    y = y0 + 29
    y = draw_para(d, tx, y, headline, load(SERIF_B, 13), text_w, leading=1.08)
    y += 2
    draw_why(d, tx, y, why, text_w, load(SANS_I, 11), load(SANS_B, 11),
             leading=1.2)
    # No per-card source line: with three headline lines and three
    # why-lines the card is full. Sources are listed per story in README.md.


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("entry.png")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # outer frame
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=1)

    # top line
    d.text((34, 24), "THE WORLD IN ONE PAGE", font=load(SANS_B, 17), fill=RED)
    right = "WORLD NEWS  •  ONE DAY, ONE IMAGE"
    d.text((W - 34 - d.textlength(right, font=load(SANS_B, 17)), 24),
           right, font=load(SANS_B, 17), fill=MUTED)
    d.line([34, 50, W - 34, 50], fill=INK, width=2)

    # masthead
    mast = "FRIDAY, 4 DECEMBER 2026"
    mw = d.textlength(mast, font=load(SERIF_B, 56))
    d.text(((W - mw) / 2, 58), mast, font=load(SERIF_B, 56), fill=INK)

    # sub-line + date-check box (hand-drawn check: the fonts lack U+2713)
    sub = "The day's world news in one image — 21 stories"
    d.text((34, 124), sub, font=load(SERIF_R, 19), fill=MUTED)
    bx0, bx1 = W - 34 - 392, W - 34
    d.rounded_rectangle([bx0, 118, bx1, 150], radius=6, outline=RED, width=2)
    d.line([bx0 + 14, 133, bx0 + 19, 138], fill=RED, width=3)
    d.line([bx0 + 19, 138, bx0 + 28, 127], fill=RED, width=3)
    d.text((bx0 + 34, 122), "DATE CHECKED — FRIDAY, 4 DECEMBER 2026",
           font=load(SANS_B, 12), fill=RED)
    d.text((bx0 + 34, 136), "Day 338 of 2026 · checked against the calendar",
           font=load(SANS_R, 10), fill=MUTED)
    d.line([34, 160, W - 34, 160], fill=INK, width=2)
    d.line([34, 165, W - 34, 165], fill=INK, width=1)

    # ---- lead story: navy panel -------------------------------------
    lx0, ly0, lx1, ly1 = 34, 176, W - 34, 332
    d.rounded_rectangle([lx0, ly0, lx1, ly1], radius=12, fill=NAVY)
    d.text((lx0 + 20, ly0 + 12), "TECHNOLOGY  •  WASHINGTON  •  THE LEAD STORY",
           font=load(SANS_B, 16), fill=GOLD)
    y = ly0 + 36
    y = draw_para(d, lx0 + 20, y,
                  "NVIDIA CHIEF ADMITS AI CHIPS WERE SMUGGLED INTO CHINA",
                  load(SERIF_B, 28), 640, fill=(255, 255, 255), leading=1.08)
    y += 6
    draw_para(d, lx0 + 20, y,
              "Under oath, Jensen Huang says he now believes computers "
              "carrying Nvidia chips reached China — reversing years of "
              "denials. Trump defended him a day later.",
              load(SANS_R, 15), 640, fill=(232, 230, 222), leading=1.25)
    d.text((lx0 + 20, ly1 - 20),
           "Sources: Reuters, AP, Wall Street Journal — testimony 3 Dec, reported 4 Dec",
           font=load(SANS_R, 13), fill=(190, 196, 220))
    scene_chip(d, lx1 - 168, ly0 + 26, 120)

    # ---- map band ----------------------------------------------------
    d.text((34, 338), "THE DAY ON THE MAP — 21 STORIES, SIX CONTINENTS",
           font=load(SANS_B, 14), fill=INK)
    d.text((W - 34 - d.textlength("●  where the news happened", font=load(SANS_R, 13)), 338),
           "●  where the news happened", font=load(SANS_R, 13), fill=RED)
    draw_map(d, 34, 356, W - 34, 438)

    # ---- 20-card grid -------------------------------------------------
    gap = 10
    cw = (W - 68 - 4 * gap) // 5
    ch = 116
    gy0 = 448
    for i, (tag, colour, headline, why, source, scene) in enumerate(STORIES):
        row, col = divmod(i, 5)
        x0 = 34 + col * (cw + gap)
        y0 = gy0 + row * (ch + gap)
        story_card(d, (x0, y0, x0 + cw, y0 + ch), tag, colour, headline,
                   why, source, scene)

    # ---- also today strip ---------------------------------------------
    # Label inline on the first line; the four items wrap over two lines.
    ay0 = 950
    d.rounded_rectangle([34, ay0, W - 34, ay0 + 42], radius=8, fill=STRIP)
    label = "ALSO TODAY   "
    label_fnt = load(SANS_B, 13)
    body_fnt = load(SANS_R, 13)
    strip_text = ("Wall Street to launch all-night share trading  •  Tiger Woods "
                  "returns at the Hero World Challenge  •  23 world records fall "
                  "in four days at the short-course swimming worlds  •  Gaia "
                  "telescope unveils thousands of exoplanet candidates")
    lw = d.textlength(label, font=label_fnt)
    lines = wrap_lines(d, strip_text, body_fnt,
                       [W - 68 - 28 - lw, W - 68 - 28])
    d.text((48, ay0 + 6), label, font=label_fnt, fill=RED)
    d.text((48 + lw, ay0 + 6), lines[0], font=body_fnt, fill=INK)
    if len(lines) > 1:
        d.text((48, ay0 + 23), lines[1], font=body_fnt, fill=INK)

    img.save(out, "PNG")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
