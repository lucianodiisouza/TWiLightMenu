#!/usr/bin/env python3
"""Generate the PRIMODEV battery, volume icons and L/R shoulder buttons.

Both are drawn on the top screen pixel by pixel from RGBA PNGs: only fully
opaque pixels are drawn, everything else shows the background. The shoulder
labels ("previous"/"next") are drawn by the menu itself over the buttons, at
ShoulderLTextX/Y and ShoulderRTextX/Y from theme.ini.

Usage:
    python3 generate_ui.py [--out DIR] [--preview PNG]

Requires Pillow.
"""

import argparse
import os

from PIL import Image, ImageDraw

from generate_icons import GLYPHS

CLEAR = (0, 0, 0, 0)
BLACK = (0, 0, 0, 255)
WHITE = (255, 255, 255, 255)
PINK = (255, 144, 232, 255)
YELLOW = (255, 201, 0, 255)
GREEN = (35, 160, 148, 255)
GRAY = (229, 229, 224, 255)
DARK_GRAY = (150, 150, 142, 255)
RED = (255, 0, 0, 255)

SHOULDER_W, SHOULDER_H = 78, 20
BATTERY_W, BATTERY_H = 18, 11
VOLUME_W, VOLUME_H = 18, 12


def glyph(d, ch, x, y, fill):
    for gy, row in enumerate(GLYPHS[ch]):
        for gx, bit in enumerate(row):
            if bit == "#":
                d.point((x + gx, y + gy), fill=fill)


def shoulder(side, active):
    """A tab with a black border, hard shadow and a square L/R badge.

    The left tab sits at x=0 and the right one ends at x=255, so the shadow
    goes to the right on L and the border hugs the screen edge on R.
    """
    img = Image.new("RGBA", (SHOULDER_W, SHOULDER_H), CLEAR)
    d = ImageDraw.Draw(img)
    fill = YELLOW if active else GRAY
    shadow = PINK if active else DARK_GRAY
    badge = BLACK if active else DARK_GRAY
    if side == "L":
        body = (0, 1, 73, SHOULDER_H - 1)
        d.rectangle((body[2] + 1, body[1] + 3, body[2] + 3, body[3]), fill=shadow)
        badge_x = 3
    else:
        body = (1, 1, 74, SHOULDER_H - 1)
        d.rectangle((body[2] + 1, body[1] + 3, body[2] + 3, body[3]), fill=shadow)
        badge_x = 61
    d.rectangle(body, fill=BLACK)
    x0, y0, x1, y1 = body
    # 2px border on the top and on both sides; the bottom runs off the screen
    d.rectangle((x0 + 2, y0 + 2, x1 - 2, y1), fill=fill)
    d.rectangle((badge_x, 5, badge_x + 10, 15), fill=badge)
    glyph(d, side, badge_x + 3, 7, WHITE if active else GRAY)
    return img


def battery(level=None, fill=GREEN, bolt=False, solid=None):
    """18x11 battery: black outline, nub on the right, 4 segments inside."""
    img = Image.new("RGBA", (BATTERY_W, BATTERY_H), CLEAR)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 1, 15, 9), fill=BLACK)
    d.rectangle((1, 2, 14, 8), fill=WHITE)
    d.rectangle((16, 3, 17, 7), fill=BLACK)
    if solid is not None:
        d.rectangle((2, 3, 13, 7), fill=solid)
    for i in range(level or 0):
        x = 2 + i * 3
        d.rectangle((x, 3, x + 1, 7), fill=fill)
    if bolt:
        for x, y in [(8, 3), (7, 4), (6, 5), (7, 5), (8, 5), (9, 5), (8, 6), (7, 7)]:
            d.point((x, y), fill=BLACK)
    return img


def volume(level):
    """18x12 speaker with 0-4 bars; level 0 is muted (red cross)."""
    img = Image.new("RGBA", (VOLUME_W, VOLUME_H), CLEAR)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 4, 2, 7), fill=BLACK)
    for i, x in enumerate(range(3, 7)):  # cone widens to the right
        d.rectangle((x, 3 - i, x, 8 + i), fill=BLACK)
    if level == 0:
        for i in range(8):  # 2px-thick X over rows 2-9
            d.point((9 + i, 2 + i), fill=RED)
            d.point((10 + i, 2 + i), fill=RED)
            d.point((16 - i, 2 + i), fill=RED)
            d.point((17 - i, 2 + i), fill=RED)
        return img
    for i in range(level):
        h = 2 + i * 2  # bars grow: 2, 4, 6, 8 px, centered on the speaker
        x = 9 + i * 2
        d.rectangle((x, 6 - h // 2, x, 5 + h // 2 + (h % 2)), fill=BLACK)
    return img


def build():
    ui = {}
    for side in "LR":
        ui["ui/%sshoulder" % side] = shoulder(side, True)
        ui["ui/%sshoulder_greyed" % side] = shoulder(side, False)

    colours = {1: RED, 2: YELLOW, 3: GREEN, 4: GREEN}
    ui["battery/battery0"] = battery(0)
    for n in range(1, 5):
        ui["battery/battery%d" % n] = battery(n, colours[n])
        ui["battery/battery%dpurple" % n] = battery(n, PINK)
    ui["battery/batterycharge"] = battery(solid=YELLOW, bolt=True)
    ui["battery/batterychargeblink"] = battery(solid=WHITE, bolt=True)
    ui["battery/batteryfull"] = battery(4, GREEN)
    ui["battery/batteryfullDS"] = battery(4, GREEN)
    ui["battery/batterylow"] = battery(1, RED)
    for n in range(5):
        ui["volume/volume%d" % n] = volume(n)
    return ui


def preview(ui, path, scale=4):
    names = sorted(ui)
    w = sum(ui[n].width + 4 for n in names)
    h = max(ui[n].height for n in names)
    sheet = Image.new("RGBA", (w, h), (244, 244, 240, 255))
    x = 0
    for n in names:
        sheet.alpha_composite(ui[n], (x, 0))
        x += ui[n].width + 4
    sheet.resize((w * scale, h * scale), Image.NEAREST).save(path)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.join(
        here, "..", "_nds", "TWiLightMenu", "dsimenu", "themes", "PRIMODEV")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=default_out, help="theme folder to write")
    ap.add_argument("--preview", help="also save a scaled contact sheet PNG here")
    args = ap.parse_args()

    ui = build()
    for name, img in sorted(ui.items()):
        path = os.path.join(args.out, name + ".png")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        img.save(path, optimize=True)
        print("wrote", os.path.relpath(path))
    if args.preview:
        preview(ui, args.preview)


if __name__ == "__main__":
    main()
