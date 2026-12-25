"""Turn terminal text with ANSI colours into an image, one cell at a time."""

from __future__ import annotations

import re
from pathlib import Path
from typing import NamedTuple

from PIL import Image, ImageDraw, ImageFont

RGB = tuple[int, int, int]

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
FONT_SIZE = 20
PADDING = 18
BACKGROUND: RGB = (24, 24, 27)
FOREGROUND: RGB = (228, 228, 231)
BASE_COLORS: list[RGB] = [
    (60, 60, 60),
    (224, 82, 82),
    (98, 190, 98),
    (214, 178, 72),
    (92, 148, 245),
    (200, 110, 220),
    (72, 190, 205),
    (210, 210, 210),
]
COLOR_CODE = re.compile(r"(\x1b\[[0-9;:]*m)")
# Column and row of each braille dot, from the lowest bit of the code point up.
BRAILLE_DOTS = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]


class Cell(NamedTuple):
    """One character of the terminal and its style."""

    char: str
    foreground: RGB
    background: RGB | None
    bold: bool


def strip_colors(text: str) -> str:
    """Remove the ANSI colour codes."""
    return COLOR_CODE.sub("", text)


def palette_color(index: int) -> RGB:
    """Return the colour of an entry in the 256-colour palette."""
    if index < 8:
        return BASE_COLORS[index]
    if index < 16:
        red, green, blue = BASE_COLORS[index - 8]
        return min(255, red + 35), min(255, green + 35), min(255, blue + 35)
    if index < 232:
        levels = [0, 95, 135, 175, 215, 255]
        cube = index - 16
        return levels[cube // 36], levels[cube // 6 % 6], levels[cube % 6]
    grey = 8 + (index - 232) * 10
    return grey, grey, grey


def parse_line(line: str) -> list[Cell]:
    """Split a line into cells, following its colour codes."""
    foreground, background, bold = FOREGROUND, None, False
    cells: list[Cell] = []
    for part in COLOR_CODE.split(line):
        if not COLOR_CODE.fullmatch(part):
            cells += [Cell(char, foreground, background, bold) for char in part]
            continue
        codes = [int(code or 0) for code in re.split("[;:]", part[2:-1])]
        while codes:
            code = codes.pop(0)
            if code == 0:
                foreground, background, bold = FOREGROUND, None, False
            elif code in (1, 22):
                bold = code == 1
            elif code in (38, 48):
                if codes.pop(0) == 5:
                    color = palette_color(codes.pop(0))
                else:
                    color = (codes.pop(0), codes.pop(0), codes.pop(0))
                if code == 38:
                    foreground = color
                else:
                    background = color
            elif code == 39:
                foreground = FOREGROUND
            elif code == 49:
                background = None
            elif 30 <= code < 38:
                foreground = palette_color(code - 30)
            elif 90 <= code < 98:
                foreground = palette_color(code - 82)
            elif 40 <= code < 48:
                background = palette_color(code - 40)
    return cells


def save_image(text: str, path: Path) -> None:
    """Draw terminal text and save it as PNG."""
    regular = ImageFont.truetype(str(FONT_DIR / "DejaVuSansMono.ttf"), FONT_SIZE)
    bold = ImageFont.truetype(str(FONT_DIR / "DejaVuSansMono-Bold.ttf"), FONT_SIZE)
    width, height = round(regular.getlength("M")), sum(regular.getmetrics())
    lines = text.rstrip("\n").split("\n")
    margin = min(
        len(plain) - len(plain.lstrip()) for line in lines if (plain := strip_colors(line)).strip()
    )
    rows = [parse_line(line)[margin:] for line in lines]
    size = (max(map(len, rows)) * width + 2 * PADDING, len(rows) * height + 2 * PADDING)
    image = Image.new("RGB", size, BACKGROUND)
    draw = ImageDraw.Draw(image)
    for row, cells in enumerate(rows):
        for column, cell in enumerate(cells):
            x, y = PADDING + column * width, PADDING + row * height
            if cell.background:
                draw.rectangle((x, y, x + width - 1, y + height - 1), fill=cell.background)
            if 0x2800 <= ord(cell.char) <= 0x28FF:
                # DejaVu Sans Mono has no braille, and Pillow does not fall back to another font.
                for bit, (dot_x, dot_y) in enumerate(BRAILLE_DOTS):
                    if (ord(cell.char) - 0x2800) >> bit & 1:
                        cx = x + width * (0.25 + 0.5 * dot_x)
                        cy = y + height * (0.125 + 0.25 * dot_y)
                        draw.ellipse((cx - 1.9, cy - 1.9, cx + 1.9, cy + 1.9), fill=cell.foreground)
            elif cell.char != " ":
                font = bold if cell.bold else regular
                draw.text((x, y), cell.char, font=font, fill=cell.foreground)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, optimize=True)
