#!/usr/bin/env python3
"""Generate the PRIMODEV DSi-menu theme backgrounds for TWiLight Menu++.

Draws the neo-brutalist PRIMODEV look (cream background, thick black borders,
hard offset shadows, pink/yellow accents) as 256x192 PNGs. TWiLight Menu++
loads PNG theme assets directly, and every asset the theme omits falls back
to the built-in white DSi theme.

Usage:
    python3 generate_theme.py [--out DIR] [--font PATH]

Requires Pillow.
"""

import argparse
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 256, 192

# primo-brutality palette
CREAM = (244, 244, 240)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
PINK = (255, 144, 232)
YELLOW = (255, 201, 0)
GREEN = (35, 160, 148)
GRAY = (229, 229, 224)
DOT = (214, 214, 206)

# Pure magenta (RGB555 0x7C1F) is transparent: the user photo shows through.
MAGENTA = (255, 0, 255)

# Layout taken from the stock DSi themes
PHOTO = (24, 24, 231, 179)        # inclusive; must stay magenta on top.png
STRIP_H = 18                      # top status strip (volume, battery, clock)
BAR_Y = 170                       # bottom bar behind the L/R shoulder buttons
BUBBLE = (6, 6, 249, 76)          # title bubble on bottom_bubble.png
TIP_X = 122                       # bubble tip, left edge (sprite is 11px wide)
MOVE_BIG = (107, 24, 149, 66)     # big box on bottom_moving.png
MOVE_SMALL = [(52, 114), (128, 114), (204, 114)]

SHADOW = 4
DEFAULT_FONT = "/System/Library/Fonts/Supplemental/Arial Black.ttf"


def base(dots=True):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    if dots:
        for y in range(STRIP_H + 6, BAR_Y - 2, 8):
            for x in range(4, W, 8):
                d.point((x, y), DOT)
    return img, d


def brutal_box(d, box, fill, shadow=BLACK, border=2, offset=SHADOW):
    x0, y0, x1, y1 = box
    d.rectangle((x0 + offset, y0 + offset, x1 + offset, y1 + offset), fill=shadow)
    d.rectangle(box, fill=BLACK)
    d.rectangle((x0 + border, y0 + border, x1 - border, y1 - border), fill=fill)


def bottom_bar(d):
    d.rectangle((0, BAR_Y, W - 1, BAR_Y + 1), fill=BLACK)
    d.rectangle((0, BAR_Y + 2, W - 1, H - 1), fill=GRAY)
    for x in range(2, W, 6):
        d.rectangle((x, H - 5, x + 2, H - 4), fill=BLACK)


def wordmark(d, font_path, text, center_y, size, fill=PINK):
    font = ImageFont.truetype(font_path, size)
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    x = (W - (r - l)) // 2 - l
    y = center_y - (b - t) // 2 - t
    # hard shadow, then black outline, then fill
    d.text((x + 3, y + 3), text, font=font, fill=BLACK)
    for dx in (-2, -1, 0, 1, 2):
        for dy in (-2, -1, 0, 1, 2):
            d.text((x + dx, y + dy), text, font=font, fill=BLACK)
    d.text((x, y), text, font=font, fill=fill)


def top():
    img, d = base()
    # status strip
    d.rectangle((0, 0, W - 1, STRIP_H - 1), fill=YELLOW)
    d.rectangle((0, STRIP_H, W - 1, STRIP_H + 1), fill=BLACK)
    # photo frame: black border, pink hard shadow, magenta hole
    x0, y0, x1, y1 = PHOTO
    brutal_box(d, (x0 - 3, y0 - 3, x1 + 3, y1 + 3), MAGENTA, shadow=PINK, border=3)
    d.rectangle(PHOTO, fill=MAGENTA)
    # corner stickers
    d.rectangle((4, BAR_Y + 4, 16, BAR_Y + 16), fill=BLACK)
    d.rectangle((5, BAR_Y + 5, 15, BAR_Y + 15), fill=GREEN)
    d.rectangle((W - 17, BAR_Y + 4, W - 5, BAR_Y + 16), fill=BLACK)
    d.rectangle((W - 16, BAR_Y + 5, W - 6, BAR_Y + 15), fill=YELLOW)
    return img


def bottom(font_path):
    img, d = base()
    wordmark(d, font_path, "PRIMODEV", 44, 30)
    bottom_bar(d)
    return img


def bottom_bubble():
    img, d = base()
    brutal_box(d, BUBBLE, WHITE)
    # tip: the theme sprite draws over it, this keeps the shadow consistent
    _, _, _, by = BUBBLE
    d.polygon([(TIP_X, by - 1), (TIP_X + 10, by - 1), (TIP_X + 5, by + 6)], fill=BLACK)
    d.polygon([(TIP_X + 2, by - 2), (TIP_X + 8, by - 2), (TIP_X + 5, by + 2)], fill=WHITE)
    bottom_bar(d)
    return img


def bottom_moving():
    img, d = base()
    brutal_box(d, MOVE_BIG, WHITE, shadow=PINK, border=3)
    cx = (MOVE_BIG[0] + MOVE_BIG[2]) // 2
    cy = (MOVE_BIG[1] + MOVE_BIG[3]) // 2
    d.rectangle((cx - 3, cy - 3, cx + 3, cy + 3), fill=BLACK)
    for x, y in MOVE_SMALL:
        brutal_box(d, (x - 6, y - 6, x + 6, y + 6), YELLOW, border=2, offset=2)
    bottom_bar(d)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.join(
        here, "..", "_nds", "TWiLightMenu", "dsimenu", "themes", "PRIMODEV")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=default_out, help="theme folder to write")
    ap.add_argument("--font", default=DEFAULT_FONT, help="bold TTF for the wordmark")
    args = ap.parse_args()

    bg = os.path.join(args.out, "background")
    os.makedirs(bg, exist_ok=True)
    images = {
        "top": top(),
        "bottom": bottom(args.font),
        "bottom_bubble": bottom_bubble(),
        "bottom_moving": bottom_moving(),
    }
    for name, img in images.items():
        assert img.size == (W, H) and img.mode == "RGB"
        path = os.path.join(bg, name + ".png")
        img.save(path, optimize=True)
        print("wrote", os.path.relpath(path))


if __name__ == "__main__":
    main()
