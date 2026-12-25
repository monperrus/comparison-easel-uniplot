"""Draw uniplot charts in the layout of easel.

uniplot draws the curves and the gridlines. This module adds the header with max, last, min and
mean, and moves the y axis from the right, where uniplot always puts it, to the left.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Any

from uniplot import plot_to_string

from _terminal_image import COLOR_CODE, strip_colors

GREY_RGB = (110, 110, 115)
SERIES_COLORS = [("blue", 34), ("yellow", 33), ("green", 32)]


def grey(text: str) -> str:
    """Colour text grey."""
    return f"\x1b[38;5;242m{text}\x1b[0m"


def bold(text: str) -> str:
    """Make text bold."""
    return f"\x1b[1m{text}\x1b[0m"


def format_number(value: float) -> str:
    """Format a number with at most one decimal."""
    return f"{value:,.0f}" if abs(value) >= 100 or value == int(value) else f"{value:.1f}"


def slice_columns(line: str, start: int, stop: int) -> str:
    """Slice a line by visible column, keeping every colour code."""
    result, column = "", 0
    for part in COLOR_CODE.split(line):
        if COLOR_CODE.fullmatch(part):
            result += part
            continue
        result += part[max(0, start - column) : max(0, stop - column)]
        column += len(part)
    return result


def summary(values: Sequence[float], x_names: Sequence[str], unit: str, color: int) -> str:
    """Return the max, last, min and mean of a series on one line."""

    def number(value: float) -> str:
        return f"\x1b[{color}m{format_number(value)}{unit}\x1b[0m"

    peak = x_names[values.index(max(values))]
    mean = sum(values) / len(values)
    return (
        f"{grey('max')} {number(max(values))} {grey('at ' + peak)}  "
        f"{grey('last')} {number(values[-1])}  {grey('min')} {number(min(values))}  "
        f"{grey('mean')} {number(mean)}"
    )


def easel_like(
    title: str,
    xs: Any,
    series: dict[str, list[float]],
    x_names: Sequence[str],
    *,
    height: int,
    total_width: int = 164,
    unit: str = "",
    outline: list[float] | None = None,
    x_axis: Callable[[int], str] | None = None,
    **options: Any,
) -> str:
    """Plot series with uniplot, in the layout of easel.

    `outline` replaces the plotted values, but not the ones in the header. `x_axis` receives the
    width of the plot and returns the line of x labels, in place of the one by uniplot.
    """
    ys = [outline] if outline else list(series.values())

    def draw(width: int, gridlines: list[float]) -> list[str]:
        text: str = plot_to_string(
            xs=[xs] * len(ys),
            ys=ys,
            width=width,
            height=height,
            lines=True,
            color=[name for name, _ in SERIES_COLORS[: len(ys)]],
            character_set="braille",
            x_gridlines=[],
            y_gridlines=gridlines,
            y_gridlines_color=[GREY_RGB],
            **options,
        )
        return text.split("\n")

    def tick_values(lines: list[str], width: int) -> list[float | None]:
        labels = [strip_colors(line)[width + 2 :].strip() for line in lines[1 : height + 1]]
        return [float(label.replace(",", "")) if label else None for label in labels]

    # A first pass finds the ticks that uniplot picks; the second draws a gridline at each.
    width = total_width - 10
    ticks = [tick for tick in tick_values(draw(width, []), width) if tick is not None]
    label_width = max(len(format_number(tick) + unit) for tick in ticks)
    width = total_width - label_width - 4
    lines = draw(width, ticks)
    row_ticks = tick_values(lines, width)
    if [tick for tick in row_ticks if tick is not None] != ticks:
        raise RuntimeError("uniplot changed its ticks between the two passes")

    indent = " " * (label_width + 2)
    result = [bold(title)]
    for (name, values), (_, color) in zip(series.items(), SERIES_COLORS, strict=False):
        start = indent if len(series) == 1 else f"\x1b[{color}m⣿\x1b[0m "
        result.append(f"{start}{bold(name)}  {summary(values, x_names, unit, color)}")
    for line, tick in zip(lines[1 : height + 1], row_ticks, strict=True):
        label = "" if tick is None else format_number(tick) + unit
        axis = "│" if tick is None else "┤"
        plot_area = slice_columns(line, 1, width + 1)
        result.append(grey(f"{label:>{label_width}} {axis}") + plot_area)
    x_labels = x_axis(width) if x_axis else strip_colors(lines[height + 2])
    result.append(grey(indent[:-1] + "└" + "─" * width))
    result.append(grey(indent[:-1] + x_labels))
    return "\n".join(result)
