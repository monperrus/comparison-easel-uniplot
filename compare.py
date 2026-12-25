"""Draw the images of the comparison: easel from its captures, uniplot from the data."""

from __future__ import annotations

import argparse
import csv
import json
from collections.abc import Callable
from datetime import date
from pathlib import Path

import numpy as np
from uniplot import histogram_to_string, plot_to_string, sparkline_to_string

from _easel_layout import easel_like
from _terminal_image import save_image

ROOT = Path(__file__).parent
# Share of its slot that a column fills.
COLUMN_FILL = 0.92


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


def day_name(day: date) -> str:
    """Return a date such as Dec 7."""
    return f"{day:%b} {day.day}"


def line_chart(name: str, *, height: int, y_as_log: bool = False) -> str:
    """Draw one series over days."""
    days, series = read_series(name)
    xs = np.array(days, dtype="datetime64[D]")
    names = [day_name(day) for day in days]
    title = name.replace("-", " ")
    return easel_like(title, xs, series, names, height=height, y_as_log=y_as_log)


def three_series() -> str:
    """Draw three series over months."""
    days, series = read_series("three-series")
    xs = np.array(days, dtype="datetime64[D]")
    names = [f"{day:%b}" for day in days]
    return easel_like("three series", xs, series, names, height=9, unit="ms")


def columns() -> str:
    """Draw one column per month, as a filled outline: uniplot has no columns."""
    days, series = read_series("columns")
    names = [f"{day:%b}" for day in days]
    xs: list[float] = []
    outline: list[float] = []
    for slot, value in enumerate(series["revenue"]):
        xs += [slot, slot, slot + COLUMN_FILL, slot + COLUMN_FILL]
        outline += [0, value, value, 0]

    def x_axis(width: int) -> str:
        labels = [" "] * (width + 4)
        for slot, name in enumerate(names):
            start = int((slot + COLUMN_FILL / 2) / len(names) * width)
            labels[start : start + 3] = name
        return " " + "".join(labels)

    return easel_like(
        "columns",
        xs,
        series,
        names,
        height=8,
        total_width=160,
        outline=outline,
        x_axis=x_axis,
        fill=[0],
        x_min=0,
        x_max=len(names) - 0.05,
        y_min=0,
    )


def sparklines() -> str:
    """Draw one sparkline per service, all on one scale."""
    _, series = read_series("sparklines")
    lines = [
        f"{name:<6}" + sparkline_to_string(series[name], width=60, y_min=0, y_max=50)
        for name in ("queue", "api", "web", "db", "cache")
    ]
    return "\n".join(lines)


def scatter() -> str:
    """Draw weight by height, in the layout of uniplot."""
    data = {name: [float(x) for x in values] for name, values in read_columns("scatter").items()}
    text: str = plot_to_string(
        xs=data["height"],
        ys=data["weight"],
        title="scatter: weight (kg) by height (cm)",
        width=150,
        height=10,
        color=True,
        character_set="braille",
        x_gridlines=[],
        y_gridlines=[],
    )
    return text


def histogram() -> str:
    """Draw the histogram of 2,000 random values, in the layout of uniplot."""
    return histogram_to_string(
        np.random.default_rng(1).normal(100, 15, 2000),
        bins=30,
        title="histogram, 2,000 values",
        width=150,
        height=10,
        color=True,
        character_set="braille",
    )


UNIPLOT_CHARTS: dict[str, Callable[[], str]] = {
    "line": lambda: line_chart("line", height=11),
    "three-series": three_series,
    "dense": lambda: line_chart("dense", height=9),
    "log-scale": lambda: line_chart("log-scale", height=11, y_as_log=True),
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
