"""Water Quality Stripes: three nutrient concentration panels for one river.

Input workbook (first sheet): A1 river name; row 2 headers; columns
A Year, B orthophosphorus (ug P/L), C ammonium (mg NH4-N/L),
D nitrate (mg NO3-N/L); data from row 3. Missing values stay missing.
The colour classes are visual categories, NOT regulatory standards.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patheffects as effects
import numpy as np
from matplotlib.colors import to_rgb
from openpyxl import load_workbook


@dataclass(frozen=True)
class Nutrient:
    name: str
    column: int
    unit: str
    thresholds: tuple[float, ...]  # descending; each threshold begins a darker class
    dark: str
    light: str


# Fixed classes used by the original plotting approach. These are display
# categories, not environmental quality standards. See README for limitations.
NUTRIENTS = (
    Nutrient('Orthophosphate-P', 2, 'ug P/L',
             (4000, 3000, 2500, 2000, 1500, 1000, 800, 600, 500, 400,
              350, 300, 250, 200, 150, 100, 75, 50, 30), '#0B2A5B', '#EAF0F7'),
    Nutrient('Nitrate-N', 4, 'mg NO3-N/L',
             (10, 9, 8.5, 8, 7.5, 7, 6.5, 6, 5.5, 5, 4.5, 4, 3.5, 3,
              2.5, 2, 1.5, 1, .5), '#6E0B3C', '#FDEBF5'),
    Nutrient('Ammonium-N', 3, 'mg NH4-N/L',
             (4, 3, 2.5, 2, 1.5, 1, .9, .8, .7, .6, .5, .4, .3, .2,
              .1, .05, .025, .01), '#0B3D1A', '#FBFEFB'),
)


# Original discrete palette hex codes, retained exactly rather than interpolated.
PALETTES = {
    'Orthophosphate-P': ['#0B2A5B','#16356A','#214178','#2C4C87','#385896','#4564A3','#5270B0','#5F7CBD','#6C88C9','#7894D3','#92ACE4','#9FB8EA','#99B6E6','#ADC8EA','#B7D1EC','#C1DAEE','#CBDFF0','#D5E4F2','#DFE9F4','#EAF0F7'],
    'Nitrate-N': ['#6E0B3C','#7C1145','#8A184E','#982058','#A62962','#B4346C','#C14177','#CC5082','#D7608D','#E17099','#E77EA3','#EB8BAE','#EE98B8','#F1A5C2','#F4B2CC','#F6BED5','#F8CADE','#FAD6E7','#FCE1EF','#FDEBF5'],
    'Ammonium-N': ['#0B3D1A','#145223','#1C672C','#257D36','#2E9340','#39A64C','#49B562','#5BC579','#6DD08C','#84D99E','#9AE1AF','#AFE8BF','#C2EECB','#D2F3D7','#DFF6E0','#E9F8E8','#F0FAEF','#F6FCF5','#FBFEFB'],
}

def palette(nutrient: Nutrient) -> np.ndarray:
    """Return the original, individually specified concentration-class colours."""
    return np.array([to_rgb(c) for c in PALETTES[nutrient.name]])


def read_data(path: Path) -> tuple[str, dict[int, list[float]]]:
    if not path.is_file():
        raise FileNotFoundError(f'Input workbook not found: {path}')
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook.worksheets[0]
        name = str(sheet['A1'].value or 'River').strip()
        records = {}
        for row in sheet.iter_rows(min_row=3, max_col=4, values_only=True):
            year = row[0]
            if year is None:
                continue
            if isinstance(year, bool) or not isinstance(year, (int, float)) or not float(year).is_integer():
                raise ValueError(f'Invalid year: {year!r}')
            year = int(year)
            if year in records:
                raise ValueError(f'Duplicate year: {year}')
            values = []
            for nutrient in NUTRIENTS:
                raw = row[nutrient.column - 1]
                if raw is None or raw == '':
                    values.append(np.nan)
                    continue
                try:
                    value = float(raw)
                except (TypeError, ValueError) as exc:
                    raise ValueError(f'Invalid {nutrient.name} for {year}: {raw!r}') from exc
                if not np.isfinite(value) or value < 0:
                    raise ValueError(f'Invalid {nutrient.name} for {year}: {raw!r}')
                values.append(value)
            records[year] = values
        if not records:
            raise ValueError('No annual data found from row 3 onwards')
        return name, records
    finally:
        workbook.close()


def class_index(value: float, nutrient: Nutrient) -> int:
    if not np.isfinite(value):
        return -1
    for i, threshold in enumerate(nutrient.thresholds):
        if value >= threshold:
            return i
    return len(nutrient.thresholds)


def axis_max(values: np.ndarray) -> float:
    valid = values[np.isfinite(values)]
    if not len(valid) or np.max(valid) <= 0:
        return 1.0
    maximum = float(np.max(valid))
    exponent = np.floor(np.log10(maximum))
    base = 10 ** exponent
    return next((v * base for v in (1, 2, 5, 10) if v * base >= maximum), 10 * base)


def plot(name: str, records: dict[int, list[float]], start: int, end: int):
    years = np.arange(start, end + 1)
    fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.65))
    fig.suptitle(f'{name}: Water Quality Stripes ({start}-{end})',
                 fontsize=14, fontweight='bold', y=.99)
    fig.subplots_adjust(left=.07, right=.985, bottom=.35, top=.80, wspace=.24)

    for j, (ax, nutrient) in enumerate(zip(axes, NUTRIENTS)):
        values = np.array([records.get(int(y), [np.nan] * 3)[j] for y in years], dtype=float)
        colors = palette(nutrient)
        strip = np.ones((1, len(years), 4))
        for i, value in enumerate(values):
            idx = class_index(value, nutrient)
            strip[0, i, :3] = colors[idx] if idx >= 0 else (1, 1, 1)
        ax.imshow(strip, extent=(start - .5, end + .5, 0, 1),
                  aspect='auto', interpolation='nearest')
        ymax = axis_max(values)
        if not np.any(np.isfinite(values)):
            ax.text(0.5, 0.5, 'No data available', transform=ax.transAxes,
                    ha='center', va='center', fontsize=12, color='#555555',
                    fontweight='bold', zorder=8)
        else:
            scaled = values / ymax
            line, = ax.plot(years, scaled, color='black', linewidth=1.6, zorder=5)
            line.set_path_effects([effects.Stroke(linewidth=3.8, foreground='white'), effects.Normal()])
        ax.grid(False)
        ax.set_xlim(start - .5, end + .5)
        ax.set_ylim(0, 1)
        ax.set_yticks([0, .5, 1], [f'{v:g}' for v in (0, ymax / 2, ymax)])
        span = end - start
        step = 1 if span <= 7 else 2 if span <= 16 else 5 if span <= 40 else 10
        ticks = list(range(((start + step - 1) // step) * step, end + 1, step)) or [start]
        ax.set_xticks(ticks)
        ax.tick_params(labelsize=8)
        ax.set_title(nutrient.name, fontsize=12, fontweight='bold')
        ax.set_xlabel('Year', fontsize=9)
        ax.set_ylabel(nutrient.unit, fontsize=9)
        ax.spines[['top', 'right']].set_visible(False)

        pos = ax.get_position()
        legend = fig.add_axes([pos.x0, pos.y0 - .23, pos.width, .095])
        bar = np.ones((1, len(colors), 4))
        bar[0, :, :3] = colors[::-1]
        legend.imshow(bar, aspect='auto', extent=(0, len(colors), 0, 1), interpolation='nearest')
        legend.grid(False)
        legend.set_yticks([])
        # Numeric labels for selected discrete concentration classes.
        n = len(colors)
        positions = sorted(set([0] + [round((n - 1) * f) for f in (0.2, 0.4, 0.6, 0.8, 1)]))
        labels = []
        for k in positions:
            class_id = n - 1 - k
            if class_id == len(nutrient.thresholds):
                labels.append(f'<{nutrient.thresholds[-1]:g}')
            elif class_id == 0:
                labels.append(f'>={nutrient.thresholds[0]:g}')
            else:
                labels.append(f'{nutrient.thresholds[class_id]:g}')
        legend.set_xticks(positions, labels)
        legend.tick_params(axis='x', labelsize=8, length=0)
        legend.set_xlabel(nutrient.unit, fontsize=8)
        for spine in legend.spines.values():
            spine.set_visible(False)

    return fig


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='Input .xlsx file')
    parser.add_argument('--start-year', type=int)
    parser.add_argument('--end-year', type=int)
    parser.add_argument('--output', type=Path, default=Path('water_quality_stripes.png'))
    args = parser.parse_args()
    name, records = read_data(args.input)
    start = args.start_year if args.start_year is not None else min(records)
    end = args.end_year if args.end_year is not None else max(records)
    if start > end or end - start > 500:
        parser.error('Year range must be ascending and at most 501 years')
    if args.output.suffix.lower() not in {'.png', '.pdf', '.svg'}:
        parser.error('Output must be PNG, PDF or SVG')
    fig = plot(name, records, start, end)
    fig.savefig(args.output, dpi=300, facecolor='white')
    plt.close(fig)
    print(f'Saved {args.output} ({name}, {start}-{end})')


if __name__ == '__main__':
    main()
