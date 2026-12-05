"""Write 16-colour (4 bits per pixel) BMP files for TWiLight Menu++ sprites.

The DSi-menu theme loads sprites as 16-colour textures, and its BMP loader
(romsel_dsimenutheme/arm9/source/graphics/Texture.cpp) expects:

- a 40-byte BITMAPINFOHEADER, 4 bits per pixel, no compression;
- biSizeImage and biClrUsed filled in, palette right after the header;
- rows bottom-up and not padded, so the width must make whole 4-byte rows
  (any multiple of 8 pixels).

Palette index 0 is drawn transparent.
"""

import struct


def write_bmp4(path, width, height, pixels, palette):
    """Write a 4-bit BMP.

    pixels:  list of palette indices, row-major, top row first.
    palette: up to 16 (r, g, b) tuples; index 0 is transparent on the DS.
    """
    if width % 8:
        raise ValueError("width must be a multiple of 8, got %d" % width)
    if len(pixels) != width * height:
        raise ValueError("expected %d pixels, got %d" % (width * height, len(pixels)))
    if not 1 <= len(palette) <= 16:
        raise ValueError("palette must have 1 to 16 colours")
    if any(not 0 <= p < len(palette) for p in pixels):
        raise ValueError("pixel index outside the palette")

    colours = list(palette) + [(0, 0, 0)] * (16 - len(palette))
    row_bytes = width // 2
    image_size = row_bytes * height
    offset = 14 + 40 + 16 * 4

    rows = []
    for y in range(height - 1, -1, -1):
        row = pixels[y * width:(y + 1) * width]
        rows.append(bytes((row[x] << 4) | row[x + 1] for x in range(0, width, 2)))

    with open(path, "wb") as f:
        f.write(struct.pack("<2sIHHI", b"BM", offset + image_size, 0, 0, offset))
        f.write(struct.pack("<IiiHHIIiiII", 40, width, height, 1, 4, 0,
                            image_size, 2835, 2835, 16, 16))
        for r, g, b in colours:
            f.write(struct.pack("<BBBB", b, g, r, 0))
        f.write(b"".join(rows))


def image_to_indices(img, palette):
    """Map an RGB Pillow image onto palette indices; every colour must match exactly."""
    lookup = {tuple(c): i for i, c in enumerate(palette)}
    out = []
    for px in img.convert("RGB").getdata():
        if px not in lookup:
            raise ValueError("colour %r is not in the palette" % (px,))
        out.append(lookup[px])
    return out
