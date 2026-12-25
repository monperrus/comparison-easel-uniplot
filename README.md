# easel vs uniplot: plots in the terminal

A side-by-side comparison of two tools for drawing plots in a terminal, with coding agents in mind:

- **easel** is the chart tool built into Claude Code.
- **[uniplot](https://github.com/olavolav/uniplot)** (0.25.0) is a Python library.

In short, easel draws the better chart by default and has bars. uniplot runs everywhere, and has scatter plots and
histograms. For lines, both draw the same shape.

## Side by side

Click an image to enlarge it. All data is made up.

<table>
<tr><th width="50%">easel</th><th width="50%">uniplot</th></tr>
<tr><td colspan="2"><b>Line over time</b><br>Same shape. easel adds a header with max, last, min and mean. uniplot puts the y axis on the right and draws gridlines only where it is told to.</td></tr>
<tr><td><a href="images/easel-line.png"><img src="images/easel-line.png" alt="easel: line"></a></td><td><a href="images/uniplot-line.png"><img src="images/uniplot-line.png" alt="uniplot: line"></a></td></tr>
<tr><td colspan="2"><b>Three series</b><br>Same shape. easel marks each line with a letter at its right end. uniplot has a legend below the plot.</td></tr>
<tr><td><a href="images/easel-three-series.png"><img src="images/easel-three-series.png" alt="easel: three-series"></a></td><td><a href="images/uniplot-three-series.png"><img src="images/uniplot-three-series.png" alt="uniplot: three-series"></a></td></tr>
<tr><td colspan="2"><b>Dense line, 250 points</b><br>Same shape. easel puts more labels on both axes.</td></tr>
<tr><td><a href="images/easel-dense.png"><img src="images/easel-dense.png" alt="easel: dense"></a></td><td><a href="images/uniplot-dense.png"><img src="images/uniplot-dense.png" alt="uniplot: dense"></a></td></tr>
<tr><td colspan="2"><b>Log scale</b><br>Same shape. easel labels one more power of ten.</td></tr>
<tr><td><a href="images/easel-log-scale.png"><img src="images/easel-log-scale.png" alt="easel: log-scale"></a></td><td><a href="images/uniplot-log-scale.png"><img src="images/uniplot-log-scale.png" alt="uniplot: log-scale"></a></td></tr>
<tr><td colspan="2"><b>Columns</b><br>easel draws columns directly. uniplot has none: here each one is a filled line that follows the outline of the column.</td></tr>
<tr><td><a href="images/easel-columns.png"><img src="images/easel-columns.png" alt="easel: columns"></a></td><td><a href="images/uniplot-columns.png"><img src="images/uniplot-columns.png" alt="uniplot: columns"></a></td></tr>
<tr><td colspan="2"><b>Horizontal bars</b><br>easel only. uniplot 0.25.0 has no bar chart by category. One is proposed in <a href="https://github.com/olavolav/uniplot/pull/57">uniplot#57</a>.</td></tr>
<tr><td><a href="images/easel-bars.png"><img src="images/easel-bars.png" alt="easel: bars"></a></td><td>Not available</td></tr>
<tr><td colspan="2"><b>Parts of a whole</b><br>easel only.</td></tr>
<tr><td><a href="images/easel-share.png"><img src="images/easel-share.png" alt="easel: share"></a></td><td>Not available</td></tr>
<tr><td colspan="2"><b>Sparklines</b><br>easel adds names and figures. uniplot returns one bare line per call: from top to bottom, queue, api, web, db and cache.</td></tr>
<tr><td><a href="images/easel-sparklines.png"><img src="images/easel-sparklines.png" alt="easel: sparklines"></a></td><td><a href="images/uniplot-sparklines.png"><img src="images/uniplot-sparklines.png" alt="uniplot: sparklines"></a></td></tr>
<tr><td colspan="2"><b>Scatter plot</b><br>uniplot only. easel does not place points on two numeric axes.</td></tr>
<tr><td>Not available</td><td><a href="images/uniplot-scatter.png"><img src="images/uniplot-scatter.png" alt="uniplot: scatter"></a></td></tr>
<tr><td colspan="2"><b>Histogram</b><br>uniplot only. easel does not count values into bins.</td></tr>
<tr><td>Not available</td><td><a href="images/uniplot-histogram.png"><img src="images/uniplot-histogram.png" alt="uniplot: histogram"></a></td></tr>
</table>

## Which one to use

- **Outside Claude Code**, uniplot: easel only exists inside Claude Code.
- **In Claude Code**, easel for bars, columns and shares.
- **Cost for an agent**: Claude Code draws an easel chart on the screen itself, and the agent does not write it. A
  uniplot chart is plain text, so to show it in a reply the agent has to write it out again, character by character:
  about 2,000 characters at this width. That is slower, uses more tokens, and a character can be copied wrongly.

## How the images are made

- The easel charts were captured from a 170-column Claude Code session on 25 December 2026. The captures, with their
  colours, are in [captures/](captures). easel cannot be run from a script, so these are not regenerated.
- The uniplot charts are drawn from [data/](data) by [compare.py](compare.py). The bars and the shares use the same
  file, `bars.csv`.
- The uniplot images show its output as it is, with nothing edited afterwards. The titles, legends, colours and
  gridlines are uniplot's own options.
- uniplot 0.25.0 can only put the y axis on the right. An option for the left is proposed in
  [uniplot#56](https://github.com/olavolav/uniplot/pull/56).
- Both sides become images through the same code, [_terminal_image.py](_terminal_image.py). These are drawings of the
  terminal's characters and colours, not screenshots, so fonts and shades differ slightly from a real terminal.

To draw the images again (needs the DejaVu fonts, `fonts-dejavu-core` on Debian and Ubuntu):

```sh
uv run --extra dev python compare.py
uv run --extra dev pytest
```

## Alternatives

Stars as of 25 December 2026.

- [malevich](https://github.com/shergin/malevich) (Rust, 215 stars since August 2026) is the one to watch. It has a left
  axis and bars by category without any extra script. This is `malevich::line` 1.25.0 on `data/line.csv`:

  ```text
  240 ┤                                                          ▗▞▀▄▄▖
      │                                                        ▗▞▘    ▝▀▀▄▖
  220 ┤                                                      ▗▞▘          ▝▚
      │                                                    ▗▞▘              ▚▖
      │                                                   ▗▘                 ▝▖
  200 ┤                                                  ▗▘                   ▝▚
      │                            ▗▞▚▖                 ▗▘                      ▚▖
  180 ┤                          ▗▞▘  ▝▖               ▗▘                        ▝
      │                        ▗▞▘     ▝▚              ▞
  160 ┤             ▗▞▀▀▀▀▄▄▄▄▞▘         ▚▖           ▞
      │           ▄▀▘                     ▝▖         ▞
  140 ┤        ▗▞▀                         ▝▚▄▄▄    ▞
      │    ▄▄▞▀▘                                ▀▀▀▀
  120 ┤▄▞▀▀
      └┬──────┬───────┬──────┬───────┬──────┬──────┬───────┬──────┬───────┬──────┬
       0      1       2      3       4      5      6       7      8       9     10
  ```

- [chartli](https://github.com/ahmadawais/chartli) (TypeScript, 838 stars since March 2026) had its last push six days
  after it was created. In a quick test, its braille chart was unconnected dots with no axes.
- [YouPlot](https://github.com/red-data-tools/YouPlot) (Ruby, 4,882 stars since 2020) is the most starred. Not tested.
- [granite](https://github.com/mchav/granite) (Haskell, 86 stars since August 2025). Not tested.
