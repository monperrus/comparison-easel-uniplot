"""Check the charts against the data, and the image writer on known cells."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from _terminal_image import BACKGROUND, Cell, parse_line, save_image, strip_colors
from compare import ROOT, UNIPLOT_CHARTS, read_series

TIME_CHARTS = ["line", "three-series", "dense", "log-scale", "columns"]


@pytest.mark.parametrize("name", TIME_CHARTS)
def test_captures_show_the_maximum_of_the_data(name: str) -> None:
    capture = strip_colors((ROOT / "captures" / f"{name}.ansi").read_text())
    for values in read_series(name)[1].values():
        assert f"{max(values):,.0f}" in capture


@pytest.mark.parametrize("name", TIME_CHARTS)
def test_uniplot_charts_name_every_series(name: str) -> None:
    legend = strip_colors(UNIPLOT_CHARTS[name]()).split("\n")[-1]
    for series in read_series(name)[1]:
        assert series in legend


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
