"""Check the charts against the data, and the image writer on known cells."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from _easel_layout import slice_columns
from _terminal_image import BACKGROUND, Cell, parse_line, save_image, strip_colors
from compare import ROOT, UNIPLOT_CHARTS, read_series


@pytest.mark.parametrize("name", ["line", "three-series", "dense", "log-scale", "columns"])
def test_same_height_as_easel(name: str) -> None:
    capture = (ROOT / "captures" / f"{name}.ansi").read_text().rstrip("\n")
    assert len(UNIPLOT_CHARTS[name]().split("\n")) == len(capture.split("\n"))


@pytest.mark.parametrize("name", ["line", "three-series", "dense", "log-scale", "columns"])
def test_both_show_the_maximum_of_the_data(name: str) -> None:
    capture = strip_colors((ROOT / "captures" / f"{name}.ansi").read_text())
    chart = strip_colors(UNIPLOT_CHARTS[name]())
    for values in read_series(name)[1].values():
        maximum = f"{max(values):,.0f}"
        assert maximum in capture
        assert maximum in chart


def test_y_axis_is_on_the_left() -> None:
    rows = strip_colors(UNIPLOT_CHARTS["line"]()).split("\n")[2:-2]
    assert all(row[4] in "│┤" for row in rows)
    assert not any(row.rstrip().endswith(("0", "│")) for row in rows)


def test_slice_columns_ignores_color_codes() -> None:
    assert strip_colors(slice_columns("ab\x1b[34mcd\x1b[0mef", 1, 5)) == "bcde"


def test_parse_line_follows_colors() -> None:
    cells = parse_line("\x1b[38;2;1;2;3mx\x1b[0my")
    assert cells[0] == Cell("x", (1, 2, 3), None, False)
    assert cells[1].foreground != (1, 2, 3)


def test_braille_is_drawn_as_dots(tmp_path: Path) -> None:
    ink = []
    for text in ("a\u2800", "a⠁", "a⣿"):
        save_image(text, tmp_path / "x.png")
        with Image.open(tmp_path / "x.png") as image:
            right = image.crop((image.width // 2, 0, image.width, image.height))
            colors = right.getcolors(maxcolors=100_000) or []
        ink.append(sum(count for count, color in colors if color != BACKGROUND))
    assert ink[0] == 0 < ink[1] < ink[2]
