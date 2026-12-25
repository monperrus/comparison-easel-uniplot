"""Draw the images of the comparison: easel from its captures, uniplot from the data."""

from __future__ import annotations

import argparse
import csv
import json
from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

import numpy as np
from uniplot import histogram_to_string, plot_to_string, sparkline_to_string

from _terminal_image import save_image

ROOT = Path(__file__).parent
WIDTH = 150
GRIDLINE_COLOR = (110, 110, 115)
# Width of a column, in days of its month.
COLUMN_DAYS = 24


def read_columns(name: str) -> dict[str, list[str]]:
    """Read a data file as one list per column."""
    with (ROOT / "data" / f"{name}.csv").open() as file:
        rows = list(csv.DictReader(file))
    return {column: [row[column] for row in rows] for column in rows[0]}


def read_series(name: str) -> tuple[list[date], dict[str, list[float]]]:
    """Read a data file whose first column holds dates."""
    columns = read_columns(name)
    first, *others = columns
    days = [date.fromisoformat(day) for day in columns[first]]
    return days, {column: [float(value) for value in columns[column]] for column in others}


def line_chart(name: str, *, height: int, gridlines: list[float], **options: Any) -> str:
    """Draw every series of a data file over time."""
    days, series = read_series(name)
    text: str = plot_to_string(
        xs=[np.array(days, dtype="datetime64[D]")] * len(series),
        ys=list(series.values()),
        legend_labels=list(series),
        title=name.replace("-", " "),
        width=WIDTH,
        height=height,
        lines=True,
        color=["blue", "yellow", "green"],
        character_set="braille",
        x_gridlines=[],
        y_gridlines=gridlines,
        y_gridlines_color=[GRIDLINE_COLOR],
        **options,
    )
    return text


def columns() -> str:
    """Draw one column per month, as a filled outline: uniplot has no columns."""
    days, series = read_series("columns")
    xs: list[np.datetime64] = []
    outline: list[float] = []
    for day, value in zip(days, series["revenue"], strict=True):
        start = np.datetime64(day, "h")
        end = start + np.timedelta64(COLUMN_DAYS * 24, "h")
        xs += [start, start, end, end]
        outline += [0, value, value, 0]
    text: str = plot_to_string(
        xs=np.array(xs),
        ys=outline,
        legend_labels=["revenue"],
        title="columns",
        width=WIDTH,
        height=8,
        lines=True,
        fill=0,
        color=["blue"],
        character_set="braille",
        x_gridlines=[],
        y_gridlines=[50],
        y_gridlines_color=[GRIDLINE_COLOR],
        y_min=0,
    )
    return text


def sparklines() -> str:
    """Draw one sparkline per service, all on one scale."""
    _, series = read_series("sparklines")
    lines = [
        sparkline_to_string(series[name], width=60, y_min=0, y_max=50)
        for name in ("queue", "api", "web", "db", "cache")
    ]
    return "\n".join(lines)


def scatter() -> str:
    """Draw weight by height."""
    data = {name: [float(x) for x in values] for name, values in read_columns("scatter").items()}
    text: str = plot_to_string(
        xs=data["height"],
        ys=data["weight"],
        title="scatter: weight (kg) by height (cm)",
        width=WIDTH,
        height=10,
        color=["blue"],
        character_set="braille",
        x_gridlines=[],
        y_gridlines=[60, 80],
        y_gridlines_color=[GRIDLINE_COLOR],
    )
    return text


def histogram() -> str:
    """Draw the histogram of 2,000 random values."""
    return histogram_to_string(
        np.random.default_rng(1).normal(100, 15, 2000),
        bins=30,
        title="histogram, 2,000 values",
        width=WIDTH,
        height=10,
        color=["blue"],
        character_set="braille",
        x_gridlines=[],
        y_gridlines=[100, 200],
        y_gridlines_color=[GRIDLINE_COLOR],
    )


UNIPLOT_CHARTS: dict[str, Callable[[], str]] = {
    "line": lambda: line_chart("line", height=11, gridlines=[150, 200]),
    "three-series": lambda: line_chart(
        "three-series", height=9, gridlines=[100, 200, 300], y_unit=" ms"
    ),
    "dense": lambda: line_chart("dense", height=9, gridlines=[100, 150]),
    "log-scale": lambda: line_chart(
        "log-scale", height=11, gridlines=[100, 1_000, 10_000], y_as_log=True
    ),
    "columns": columns,
    "sparklines": sparklines,
    "scatter": scatter,
    "histogram": histogram,
}


def main() -> None:
    """Draw every image."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "images", help="folder for the PNGs")
    parser.add_argument("--json", action="store_true", help="print the paths written, as JSON")
    arguments = parser.parse_args()
    texts = {f"easel-{path.stem}": path.read_text() for path in (ROOT / "captures").glob("*.ansi")}
    texts |= {f"uniplot-{name}": draw() for name, draw in UNIPLOT_CHARTS.items()}
    written = []
    for name, text in sorted(texts.items()):
        path = arguments.output / f"{name}.png"
        save_image(text, path)
        written.append(str(path))
    if arguments.json:
        print(json.dumps(written))


if __name__ == "__main__":
    main()
