#!/usr/bin/env python3
"""Draw the front page of 4 December 2026 as a single PNG image.

Run:  python3 render.py [output-path]
Default output is entry.png next to this script. Needs Pillow and the
Liberation / DejaVu fonts that ship with most Linux desktops.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (250, 246, 236)
INK = (24, 24, 22)
RED = (178, 34, 24)
NAVY = (26, 38, 84)
GOLD = (212, 160, 38)
MUTED = (96, 92, 82)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_width, fill=INK, leading=1.28):
    """Draw wrapped paragraph at xy; return y just below the last line."""
    x, y = xy
    for line in wrap(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def chip(draw, cx, cy, s):
    """Gold microchip pictogram centred at (cx, cy), side length s."""
    half = s // 2
    gold = GOLD
    # pins
    for i in range(4):
        off = -s // 2 + (i + 1) * s // 5
        draw.rectangle([cx + off - 4, cy - half - 16, cx + off + 4, cy - half], fill=gold)
        draw.rectangle([cx + off - 4, cy + half, cx + off + 4, cy + half + 16], fill=gold)
        draw.rectangle([cx - half - 16, cy + off - 4, cx - half, cy + off + 4], fill=gold)
        draw.rectangle([cx + half, cy + off - 4, cx + half + 16, cy + off + 4], fill=gold)
    draw.rounded_rectangle(
        [cx - half, cy - half, cx + half, cy + half], radius=14, fill=gold
    )
    inner = s // 3
    draw.rectangle(
        [cx - inner, cy - inner, cx + inner, cy + inner],
        outline=(250, 246, 236), width=4,
    )


def candle(draw, cx, top, h):
    """Larger memorial candle with a visible flame and a black mourning
    ribbon sash across the body."""
    w = 22
    # teardrop flame: gold outer, orange core
    draw.polygon([(cx, top), (cx - 9, top + 14), (cx + 9, top + 14)],
                 fill=(212, 160, 38))
    draw.ellipse([cx - 9, top + 8, cx + 9, top + 26], fill=(212, 160, 38))
    draw.ellipse([cx - 4, top + 14, cx + 4, top + 25], fill=(230, 126, 34))
    # candle body
    draw.rectangle([cx - w, top + 30, cx + w, top + h], fill=(250, 246, 236),
                   outline=NAVY, width=3)
    # black mourning band: one clean diagonal sash across the body
    mid = top + 30 + (h - 30) // 2
    draw.polygon([(cx - w, mid + 2), (cx + w, mid + 12),
                  (cx + w, mid + 22), (cx - w, mid + 12)], fill=(24, 24, 22))
    # base
    draw.rectangle([cx - w - 6, top + h, cx + w + 6, top + h + 5], fill=NAVY)


def sun_thermo(draw, cx, top):
    """Sun above a thermometer pictogram."""
    draw.ellipse([cx - 16, top, cx + 16, top + 32], fill=(212, 160, 38))
    for k in range(8):
        ang = k * 3.14159 / 4
        x1 = cx + int(22 * __import__("math").cos(ang))
        y1 = top + 16 + int(22 * __import__("math").sin(ang))
        x2 = cx + int(30 * __import__("math").cos(ang))
        y2 = top + 16 + int(30 * __import__("math").sin(ang))
        draw.line([x1, y1, x2, y2], fill=(212, 160, 38), width=3)
    draw.rounded_rectangle([cx - 7, top + 42, cx + 7, top + 78], radius=7,
                           outline=(178, 34, 24), width=3)
    draw.ellipse([cx - 12, top + 70, cx + 12, top + 94], fill=(178, 34, 24))
    draw.rectangle([cx - 3, top + 52, cx + 3, top + 76], fill=(178, 34, 24))


def ballot(draw, cx, top):
    """Ballot box with a tick pictogram."""
    draw.rectangle([cx - 26, top + 26, cx + 26, top + 66], fill=(198, 110, 24))
    draw.rectangle([cx - 34, top + 16, cx + 34, top + 30], fill=(198, 110, 24))
    draw.rectangle([cx - 8, top + 20, cx + 8, top + 26], fill=PAPER)
    draw.line([cx - 20, top + 46, cx - 8, top + 58], fill=(255, 255, 255), width=5)
    draw.line([cx - 8, top + 58, cx + 20, top + 30], fill=(255, 255, 255), width=5)


def mountains(draw, cx, top):
    """Two mountains over waves pictogram."""
    draw.polygon([(cx - 34, top + 44), (cx - 12, top), (cx + 8, top + 44)],
                 fill=(18, 110, 96))
    draw.polygon([(cx - 8, top + 44), (cx + 14, top + 8), (cx + 36, top + 44)],
                 fill=(26, 38, 84))
    for dy in (52, 62):
        for x0 in range(cx - 34, cx + 34, 18):
            draw.arc([x0, top + dy, x0 + 18, top + dy + 12], 180, 360,
                     fill=(18, 110, 96), width=3)


def story_card(draw, box, band, kicker, headline, body, source, pic=None):
    """One of the four lower story cards."""
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=10, fill=(255, 255, 255),
                           outline=(190, 184, 170), width=1)
    # coloured header band clipped to the card's top
    draw.rounded_rectangle([x0, y0, x1, y0 + 34], radius=10, fill=band)
    draw.rectangle([x0, y0 + 20, x1, y0 + 34], fill=band)
    draw.text((x0 + 14, y0 + 8), kicker, font=font(SANS_BOLD, 17), fill=(255, 255, 255))
    text_w = (x1 - x0) - 28
    if pic is not None:
        text_w -= 78
    y = y0 + 46
    y = para(draw, (x0 + 14, y), headline, font(SERIF, 26), text_w, leading=1.12)
    y += 4
    y = para(draw, (x0 + 14, y), body, font(SANS, 18), text_w, leading=1.25)
    draw.text((x0 + 14, y1 - 26), source, font=font(SANS, 14), fill=MUTED)
    if pic is not None:
        pic(draw, x1 - 52, y0 + 52)


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("entry.png")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # outer frame
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=3)
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=1)

    # top line
    d.text((34, 30), "THE WORLD IN ONE PAGE", font=font(SANS_BOLD, 19), fill=RED)
    right = "WORLD NEWS  •  ONE DAY, ONE IMAGE"
    d.text((W - 34 - d.textlength(right, font=font(SANS_BOLD, 19)), 30),
           right, font=font(SANS_BOLD, 19), fill=MUTED)
    d.line([34, 58, W - 34, 58], fill=INK, width=2)

    # masthead
    mast = "FRIDAY, 4 DECEMBER 2026"
    mw = d.textlength(mast, font=font(SERIF, 62))
    d.text(((W - mw) / 2, 72), mast, font=font(SERIF, 62), fill=INK)
    sub = "The day's world news in one image — five stories that defined the day"
    sw = d.textlength(sub, font=font(SERIF_REG, 24))
    d.text(((W - sw) / 2, 146), sub, font=font(SERIF_REG, 24), fill=MUTED)
    d.line([34, 182, W - 34, 182], fill=INK, width=2)
    d.line([34, 187, W - 34, 187], fill=INK, width=1)

    # ---- lead story: navy panel -------------------------------------
    lx0, ly0, lx1, ly1 = 34, 200, W - 34, 428
    d.rounded_rectangle([lx0, ly0, lx1, ly1], radius=12, fill=NAVY)
    d.text((lx0 + 22, ly0 + 14), "TECHNOLOGY  •  WASHINGTON",
           font=font(SANS_BOLD, 19), fill=GOLD)
    lead_w = 640
    y = ly0 + 46
    y = para(d, (lx0 + 22, y),
             "NVIDIA CHIEF ADMITS AI CHIPS WERE SMUGGLED INTO CHINA",
             font(SERIF, 36), lead_w, fill=(255, 255, 255), leading=1.08)
    y += 8
    y = para(d, (lx0 + 22, y),
             "Jensen Huang tells the U.S. Senate he now believes computers "
             "carrying his company's AI chips reached China — reversing years "
             "of denials — as senators say he put national security at risk.",
             font(SANS, 18), lead_w, fill=(232, 230, 222), leading=1.25)
    d.text((lx0 + 22, ly1 - 24), "Sources: Reuters, AP, Wall Street Journal",
           font=font(SANS, 15), fill=(190, 196, 220))
    chip(d, lx1 - 108, ly0 + 118, 140)

    # ---- four lower stories -----------------------------------------
    gap = 14
    cw = (W - 68 - gap) // 2
    ch = 200
    y_top = 444
    story_card(
        d, (34, y_top, 34 + cw, y_top + ch), NAVY, "UKRAINE  •  KYIV",
        "KYIV MARKS A DAY OF MOURNING",
        "The capital mourns four killed when a missile hit an Obolon "
        "shopping centre.",
        "Source: Reuters",
        pic=lambda dr, x, y: candle(dr, x, y, 80),
    )
    story_card(
        d, (34 + cw + gap, y_top, W - 34, y_top + ch), (46, 110, 62),
        "CLIMATE  •  RECORD HEAT",
        "EL NIÑO PEAKS AS CANADA DROPS 2030 GOAL",
        "Hottest November ever, past 2.05°C above pre-industrial; Canada "
        "drops its 2030 goal.",
        "Sources: WMO, Copernicus, AP",
        pic=lambda dr, x, y: sun_thermo(dr, x, y),
    )
    story_card(
        d, (34, y_top + ch + gap, 34 + cw, y_top + 2 * ch + gap), (198, 110, 24),
        "INDIA  •  NEW DELHI",
        "INDIA PASSES 33% WOMEN'S QUOTA",
        "Parliament reserves a third of seats for women; the Lok Sabha grows "
        "to 850 seats.",
        "Source: The Hindu BusinessLine",
        pic=lambda dr, x, y: ballot(dr, x, y),
    )
    story_card(
        d, (34 + cw + gap, y_top + ch + gap, W - 34, y_top + 2 * ch + gap),
        (18, 110, 96), "NEPAL  •  KATHMANDU",
        "NEPAL'S FLOOD TOLL RISES TO 5,366",
        "Kathmandu declares 3,915 missing since August's floods dead — worst "
        "since 2015.",
        "Sources: AFP, BBC, CNN",
        pic=lambda dr, x, y: mountains(dr, x, y),
    )

    # ---- also today strip -------------------------------------------
    ay0 = y_top + 2 * ch + gap + 14
    d.rounded_rectangle([34, ay0, W - 34, ay0 + 72], radius=10, fill=(238, 230, 214))
    d.text((48, ay0 + 8), "ALSO TODAY", font=font(SANS_BOLD, 17), fill=RED)
    para(d, (48, ay0 + 30),
         "Storm floods thousands of shelters in Gaza  •  Magnitude 5.5 quake "
         "hits Turkey's Çorum province  •  Gukesh draws Game 7 of the world "
         "chess title match in Geneva",
         font(SANS, 17), W - 68 - 28, leading=1.25)

    # footer
    d.line([34, H - 62, W - 34, H - 62], fill=(190, 184, 170), width=1)
    foot = "All five stories were reported on Friday 4 December 2026  •  Drawn for make.fun — news-image-20261204"
    fw = d.textlength(foot, font=font(SANS, 15))
    d.text(((W - fw) / 2, H - 48), foot, font=font(SANS, 15), fill=MUTED)

    img.save(out, "PNG")
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
