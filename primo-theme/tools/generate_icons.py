#!/usr/bin/env python3
"""Generate the PRIMODEV DSi-menu theme sprites (icons, box, folder, settings).

Sprites are 16-colour textures on the DS, so they are drawn with hard pixel
edges in a fixed 16-colour palette and written as 4-bit BMPs into the theme's
`grf/` folder. Index 0 (magenta) is transparent.

Usage:
    python3 generate_icons.py [--out DIR] [--preview PNG]

Requires Pillow.
"""

import argparse
import math
import os

from PIL import Image, ImageDraw, ImageFilter

from bmp4 import image_to_indices, write_bmp4

MAGENTA = (255, 0, 255)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
CREAM = (244, 244, 240)
PINK = (255, 144, 232)
YELLOW = (255, 201, 0)
GREEN = (35, 160, 148)
GRAY = (229, 229, 224)
DARK_GRAY = (150, 150, 142)
RED = (255, 0, 0)

PALETTE = [MAGENTA, BLACK, WHITE, CREAM, PINK, YELLOW, GREEN, GRAY, DARK_GRAY, RED]

# 5x7 pixel font for the labels: vector fonts fall apart at 6-7 px without
# antialiasing, so the glyphs are drawn by hand.
GLYPHS = {
    "0": [".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
}
GLYPH_W, GLYPH_H = 5, 7

# name -> list of (label, fill) frames, each frame 32x32
CONSOLE_ICONS = {
    "icon_a26": [("2600", RED)],
    "icon_col": [("COL", YELLOW)],
    "icon_cpc": [("CPC", GREEN)],
    "icon_gb": [("GB", GRAY), ("GBC", PINK)],
    "icon_gba": [("GBA", PINK), ("GBA", YELLOW)],
    "icon_gbamode": [("GBA", YELLOW)],
    "icon_gg": [("GG", GREEN)],
    "icon_hb": [("HB", YELLOW)],
    "icon_img": [("IMG", WHITE)],
    "icon_int": [("INT", GRAY)],
    "icon_m5": [("M5", PINK)],
    "icon_md": [("MD", RED)],
    "icon_mini": [("MINI", GREEN)],
    "icon_msx": [("MSX", YELLOW)],
    "icon_nes": [("NES", RED)],
    "icon_ngp": [("NGP", GRAY)],
    "icon_pce": [("PCE", PINK)],
    "icon_plg": [("PLG", GREEN)],
    "icon_sg": [("SG", GRAY)],
    "icon_sms": [("SMS", RED)],
    "icon_snes": [("SNES", PINK)],
    "icon_vid": [("VID", WHITE)],
    "icon_ws": [("WS", YELLOW)],
    "icon_manual": [("?", YELLOW)],
    "icon_unk": [("?", GRAY)],
}


def canvas(w, h):
    img = Image.new("RGB", (w, h), MAGENTA)
    d = ImageDraw.Draw(img)
    return img, d


def tile(d, box, fill, border=2, shadow=3, shadow_fill=BLACK):
    x0, y0, x1, y1 = box
    if shadow:
        d.rectangle((x0 + shadow, y0 + shadow, x1 + shadow, y1 + shadow), fill=shadow_fill)
    d.rectangle(box, fill=BLACK)
    d.rectangle((x0 + border, y0 + border, x1 - border, y1 - border), fill=fill)


def pixel_text(d, text, box, fill=BLACK):
    """Draw text centered in box with the 5x7 font, at the largest scale that fits."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    for scale in (3, 2, 1):
        tw = (len(text) * GLYPH_W + (len(text) - 1)) * scale
        th = GLYPH_H * scale
        if tw <= bw and th <= bh:
            break
    else:
        raise ValueError("label %r does not fit in %dx%d" % (text, bw, bh))
    x = x0 + (bw - tw) // 2
    y = y0 + (bh - th) // 2
    for ch in text:
        for gy, row in enumerate(GLYPHS[ch]):
            for gx, bit in enumerate(row):
                if bit == "#":
                    px, py = x + gx * scale, y + gy * scale
                    d.rectangle((px, py, px + scale - 1, py + scale - 1), fill=fill)
        x += (GLYPH_W + 1) * scale


def console_frame(label, fill):
    img, d = canvas(32, 32)
    tile(d, (0, 0, 28, 28), fill)  # 2px border + 3px shadow fills 32x32
    pixel_text(d, label, (3, 3, 25, 25))  # 1px gap inside the border
    return img


def stack(frames):
    w = frames[0].width
    out = Image.new("RGB", (w, sum(f.height for f in frames)), MAGENTA)
    y = 0
    for f in frames:
        out.paste(f, (0, y))
        y += f.height
    return out


def box():
    full, d = canvas(64, 64)
    tile(d, (4, 4, 56, 56), WHITE, border=3, shadow=4)
    empty, d = canvas(64, 64)
    tile(d, (4, 4, 56, 56), GRAY, border=2, shadow=0)
    for i in range(8, 54, 6):  # dashed inner line marks an empty slot
        d.rectangle((i, 8, i + 2, 8), fill=DARK_GRAY)
        d.rectangle((i, 52, i + 2, 52), fill=DARK_GRAY)
    return stack([full, empty])


def folder():
    img, d = canvas(64, 64)
    # tab, then body, both with the same hard shadow
    d.rectangle((12, 14, 32, 22), fill=BLACK)
    d.rectangle((14, 16, 30, 22), fill=YELLOW)
    tile(d, (6, 20, 55, 54), YELLOW, border=3, shadow=4)
    d.rectangle((9, 26, 52, 27), fill=BLACK)  # opening of the folder
    return img


def gear(img, cx, cy, r_out, r_in, teeth, fill, hub=(5, 3)):
    pts = []
    for i in range(teeth * 4):
        a = 2 * math.pi * i / (teeth * 4)
        r = r_out if (i % 4) in (0, 1) else r_in
        pts.append((round(cx + r * math.cos(a)), round(cy + r * math.sin(a))))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(pts, fill=255)
    img.paste(BLACK, mask=mask)
    # shrink the same shape by 2px for an even outline all around
    img.paste(fill, mask=mask.filter(ImageFilter.MinFilter(5)))
    d = ImageDraw.Draw(img)
    ho, hi = hub
    d.ellipse((cx - ho, cy - ho, cx + ho, cy + ho), fill=BLACK)
    d.ellipse((cx - hi, cy - hi, cx + hi, cy + hi), fill=WHITE)


def settings():
    frames = []
    for bg in (CREAM, PINK):
        img, d = canvas(64, 64)
        tile(d, (4, 4, 56, 56), bg, border=3, shadow=4)
        gear(img, 30, 30, 18, 13, 8, YELLOW if bg == PINK else WHITE)
        frames.append(img)
    return stack(frames)


def start_border():
    """Selection border around the chosen game: 3 animation frames of 32x80.

    The menu draws each frame as the left half of a 64x80 border and mirrors
    it for the right half, cycling frames 0-1-2-1-0 to make it pulse; here each
    frame is inset 1px more than the last. The bottom band is solid black so
    the START label drawn on top (StartTextRenderY) stays readable.
    """
    sheet, d = canvas(32, 256)  # rows 240-255 are unused padding
    for k in range(3):
        top, inset = k * 80, k
        x0, y0, y1 = inset, top + inset, top + 79 - inset
        # 1px black + 2px yellow, open on the right (mirrored half); the box
        # sprite sits 1px inside, so the border never touches its outline
        d.rectangle((x0, y0, 31, y1), fill=BLACK)
        d.rectangle((x0 + 1, y0 + 1, 31, y1 - 1), fill=YELLOW)
        d.rectangle((x0 + 3, y0 + 3, 31, y1 - 3), fill=MAGENTA)
        d.rectangle((x0 + 3, y1 - 17, 31, y1 - 3), fill=BLACK)  # START band
    return sheet


# --- bottom bar (y 171-191): scroll arrows, scroll window, slot dots ---------

def button_arrow():
    """4 frames of 32x32, drawn at the bottom bar.

    0/1: left scroll button, normal and pressed (mirrored for the right one).
    2/3: outline of the scroll window, normal and touched, drawn on top of
         scroll_window and the slot dots.
    """
    frames = []
    for pressed in (False, True):
        img, d = canvas(32, 32)
        off = 2 if pressed else 0  # pressed: slides into its own shadow
        tile(d, (off, off, 16 + off, 18 + off), YELLOW if pressed else WHITE,
             border=2, shadow=0 if pressed else 2)
        cx, cy = 7 + off, 9 + off
        d.polygon([(cx - 2, cy), (cx + 2, cy - 4), (cx + 2, cy + 4)], fill=BLACK)
        frames.append(img)
    for touched in (False, True):
        img, d = canvas(32, 32)
        d.rectangle((0, 0, 28, 20), fill=BLACK)
        inner = 3 if touched else 2
        d.rectangle((inner, inner, 28 - inner, 20 - inner), fill=MAGENTA)
        if touched:
            d.rectangle((2, 2, 26, 2), fill=PINK)
            d.rectangle((2, 18, 26, 18), fill=PINK)
        frames.append(img)
    return stack(frames)


def scroll_window():
    """Fill of the scroll window: which part of the game row is on screen."""
    img, d = canvas(32, 32)
    d.rectangle((2, 2, 26, 18), fill=YELLOW)
    return img


def bips():
    """Slot dots on the bottom bar, 8x8 each: game, empty slot, settings."""
    frames = []
    for kind in ("game", "empty", "settings", "game"):
        img, d = canvas(8, 8)
        if kind == "empty":
            d.rectangle((3, 3, 4, 4), fill=DARK_GRAY)
        else:
            d.rectangle((2, 2, 5, 5), fill=BLACK if kind == "game" else PINK)
        frames.append(img)
    return stack(frames)


# --- game row: brackets, bubble tip, move arrow, launch dots, wireless -------

def brace():
    """Bracket at each end of the game row (mirrored for the right end)."""
    img, d = canvas(16, 128)
    d.rectangle((4, 2, 14, 4), fill=PINK)      # hard shadow, offset 2px
    d.rectangle((4, 2, 6, 80), fill=PINK)
    d.rectangle((4, 78, 14, 80), fill=PINK)
    d.rectangle((2, 0, 12, 2), fill=BLACK)
    d.rectangle((2, 0, 4, 78), fill=BLACK)
    d.rectangle((2, 76, 12, 78), fill=BLACK)
    return img


def bubble_tip():
    """Tip under the title bubble: 11x8 used (BubbleTipSpriteW/H)."""
    img, d = canvas(16, 8)
    d.polygon([(0, 0), (10, 0), (5, 6)], fill=BLACK)
    d.polygon([(3, 0), (7, 0), (5, 2)], fill=WHITE)
    return img


def moving_arrow():
    """Down arrow shown above the slot a game is being moved to."""
    img, d = canvas(32, 32)
    for off, fill in ((2, BLACK), (0, None)):
        stem = (8 + off, 1 + off, 16 + off, 12 + off)
        head = [(2 + off, 12 + off), (22 + off, 12 + off), (12 + off, 23 + off)]
        if fill:
            d.rectangle(stem, fill=fill)
            d.polygon(head, fill=fill)
        else:
            d.rectangle(stem, fill=BLACK)
            d.polygon(head, fill=BLACK)
            d.rectangle((10, 3, 14, 13), fill=YELLOW)
            d.polygon([(6, 14), (18, 14), (12, 20)], fill=YELLOW)
    return img


def launch_dot():
    """Dots that burst out when a game launches: 6 frames, growing squares."""
    frames = []
    for k in range(6):
        img, d = canvas(16, 16)
        if k:
            r = k + 1  # half-size: 4, 6, 8, 10, 12 px squares
            d.rectangle((8 - r, 8 - r, 7 + r, 7 + r), fill=BLACK)
            d.rectangle((9 - r, 9 - r, 6 + r, 6 + r), fill=PINK if k % 2 else YELLOW)
        frames.append(img)
    return stack(frames)


def wireless_icons():
    """Badge on the selection border for wireless games: local play, Wi-Fi."""
    frames = []
    for kind in ("local", "wifi"):
        img, d = canvas(32, 32)
        tile(d, (0, 0, 12, 12), YELLOW if kind == "local" else PINK, border=1, shadow=2)
        if kind == "local":
            for i, h in enumerate((2, 4, 6)):  # signal bars
                d.rectangle((3 + i * 3, 9 - h, 4 + i * 3, 9), fill=BLACK)
        else:
            pixel_text(d, "W", (2, 2, 10, 10))
        frames.append(img)
    return stack(frames)


# --- dialog: box, quick menu buttons, storage icons, loading spinner --------

def dialogbox():
    """Full-screen dialog panel; the menu slides it up from the bottom."""
    img, d = canvas(256, 192)
    tile(d, (8, 8, 243, 179), WHITE, border=3, shadow=4)
    return img


# 11x11 pixel gear: a vector gear turns into a blob at this size
SMALL_GEAR = [
    "....###....",
    "..#.###.#..",
    ".#########.",
    "..##...##..",
    "###.....###",
    "###.....###",
    "###.....###",
    "..##...##..",
    ".#########.",
    "..#.###.#..",
    "....###....",
]

QUICK_TILE = (0, 0, 22, 22)  # + 2px shadow = 25x25 of the 32x32 frame


def corner_buttons():
    """Quick menu entries in 32x32 frames: settings, system menu."""
    frames = []
    for kind in ("settings", "home"):
        img, d = canvas(32, 32)
        tile(d, QUICK_TILE, PINK if kind == "settings" else YELLOW, shadow=2)
        if kind == "settings":
            for y, row in enumerate(SMALL_GEAR):
                for x, bit in enumerate(row):
                    if bit == "#":
                        d.point((6 + x, 6 + y), fill=BLACK)
        else:
            d.polygon([(11, 4), (4, 11), (18, 11)], fill=BLACK)  # roof
            d.rectangle((6, 11, 16, 18), fill=BLACK)
            d.rectangle((8, 11, 14, 16), fill=WHITE)
            d.rectangle((10, 13, 12, 18), fill=BLACK)           # door
        frames.append(img)
    return stack(frames)


SMALL_CARTS = [("DS", YELLOW), ("DS", GRAY), ("SD", GREEN), ("GBA", PINK),
               ("?", YELLOW), ("PIC", PINK), ("DL", GREEN), ("WEB", WHITE)]


def small_carts():
    """Storage/app icons in the quick menu, in 32x32 frames.

    0 Slot-1 card, 1 no card, 2 SD card, 3 GBA mode, 4 manual,
    5 PictoChat, 6 DS Download Play, 7 Internet browser.
    """
    frames = []
    for label, fill in SMALL_CARTS:
        img, d = canvas(32, 32)
        tile(d, QUICK_TILE, fill, shadow=2)
        pixel_text(d, label, (3, 3, 19, 19))  # 1px gap inside the border
        frames.append(img)
    return stack(frames)


def progress():
    """Loading spinner, 8 frames of 16x16: one square lit, one trailing."""
    frames = []
    # 3x3 squares on a ring, clockwise from the right (top-left corners)
    spots = [(13, 7), (11, 11), (7, 13), (3, 11), (1, 7), (3, 3), (7, 1), (11, 3)]
    for f in range(8):
        img, d = canvas(16, 16)
        for k, (x, y) in enumerate(spots):
            fill = BLACK if k == f else PINK if k == (f - 1) % 8 else DARK_GRAY
            d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=fill)
        frames.append(img)
    return stack(frames)


# --- START label on the selection border's black band ----------------------

# One 64x16 frame per DS language: JP, EN, FR, DE, IT, ES, ZH, KO.
# None = reuse the stock theme's glyphs (the pixel font has no CJK).
START_TEXT = [None, "START", "OK", "START", "AVVIA", "INICIO", None, None]
STOCK_START_TEXT = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "romsel_dsimenutheme",
    "resources", "dsimenu_theme_examples", "dsi", "white", "grit", "start_text.png")


def start_text():
    stock = Image.open(STOCK_START_TEXT)
    frames = []
    for k, label in enumerate(START_TEXT):
        img, d = canvas(64, 16)
        if label:
            # 1x glyphs stretched to double height: one size for every
            # language, condensed enough to leave air inside the band
            line, ld = canvas(64, GLYPH_H)
            pixel_text(ld, label, (0, 0, 63, GLYPH_H - 1), fill=WHITE)
            img.paste(line.resize((64, GLYPH_H * 2), Image.NEAREST), (0, 1))
        else:
            src = stock.crop((0, k * 16, 64, k * 16 + 16))
            rgb = src.convert("RGB")
            for y in range(16):
                for x in range(64):
                    r, g, b = rgb.getpixel((x, y))
                    if src.getpixel((x, y)) != 0 and r + g + b > 384:
                        img.putpixel((x, y), WHITE)
        frames.append(img)
    return stack(frames)


def build():
    sprites = {name: stack([console_frame(l, f) for l, f in frames])
               for name, frames in CONSOLE_ICONS.items()}
    sprites["box"] = box()
    sprites["folder"] = folder()
    sprites["icon_settings"] = settings()
    sprites["start_border"] = start_border()
    sprites["button_arrow"] = button_arrow()
    sprites["scroll_window"] = scroll_window()
    sprites["bips"] = bips()
    sprites["brace"] = brace()
    sprites["bubble"] = bubble_tip()
    sprites["moving_arrow"] = moving_arrow()
    sprites["launch_dot"] = launch_dot()
    sprites["wirelessicons"] = wireless_icons()
    sprites["dialogbox"] = dialogbox()
    sprites["cornerbutton"] = corner_buttons()
    sprites["small_cart"] = small_carts()
    sprites["progress"] = progress()
    sprites["start_text"] = start_text()
    return sprites


def preview(sprites, path, scale=3):
    names = sorted(sprites)
    w = sum(sprites[n].width + 6 for n in names)
    h = max(sprites[n].height for n in names)
    sheet = Image.new("RGB", (w, h), (90, 90, 90))
    x = 0
    for n in names:
        im = sprites[n].copy()
        px = im.load()
        for yy in range(im.height):
            for xx in range(im.width):
                if px[xx, yy] == MAGENTA:
                    px[xx, yy] = CREAM  # how it looks on the theme background
        sheet.paste(im, (x, 0))
        x += im.width + 6
    sheet.resize((w * scale, h * scale), Image.NEAREST).save(path)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_out = os.path.join(
        here, "..", "_nds", "TWiLightMenu", "dsimenu", "themes", "PRIMODEV", "grf")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=default_out, help="grf folder to write")
    ap.add_argument("--preview", help="also save a scaled contact sheet PNG here")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    sprites = build()
    for name, img in sorted(sprites.items()):
        path = os.path.join(args.out, name + ".bmp")
        write_bmp4(path, img.width, img.height, image_to_indices(img, PALETTE), PALETTE)
        print("wrote", os.path.relpath(path))
    if args.preview:
        preview(sprites, args.preview)


if __name__ == "__main__":
    main()
