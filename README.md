# Water Quality Stripes

![River Aire Water Quality Stripes](./River%20Aire%20Water%20Quality%20Stripes.png)

Long-term water quality records contain valuable information about how rivers have changed, but these changes are not always easy to communicate using conventional graphs. We developed **Water Quality Stripes** as a simple way of presenting annual nutrient concentrations and their changes over time. Each stripe represents one year, with darker colours indicating higher concentrations and lighter colours indicating lower concentrations. Annual mean concentrations are also shown as a black line with a white outline, so that the actual concentration changes can still be seen.

This repository provides Python code for producing Water Quality Stripes for **orthophosphate-P, nitrate-N and ammonium-N**. It was developed as part of our study of long-term nutrient trends in 15 rivers in England and Wales. We have made the code available so that other researchers and catchment groups can apply the same approach to their own monitoring data. The script works with different lengths of record and uses the same colour categories for each nutrient, allowing concentrations to be compared between rivers.

> **Important:** These stripes show nutrient concentrations and their changes through time. They do not, by themselves, indicate whether a river meets environmental quality standards. The colour boundaries were chosen for visualising the data and are **not regulatory thresholds**.

## Running the code

The code requires **Python 3.10 or later** and the packages listed in `requirements.txt`. Install them using:

```bash
python -m pip install -r requirements.txt
```

### Input data

The script reads an Excel `.xlsx` workbook. The first worksheet should contain the river name in cell **A1**, column headings in **row 2**, and one row per year from **row 3** onwards:

| Column | Contents | Units |
|---|---|---|
| A | Year | Four-digit integer |
| B | Orthophosphate-P annual mean | µg P/L |
| C | Ammonium-N annual mean | mg N/L |
| D | Nitrate-N annual mean | mg N/L |

Keep the columns in this order, as the script does not identify parameters from their headings. The concentration units are also important. Nitrate and ammonium must be expressed **as nitrogen**, rather than as the nitrate or ammonium ion. The input data should be **annual mean concentrations**; the code does not calculate annual means from individual samples.

### Generate a figure

```bash
python water_quality_stripes.py "example_data.xlsx" --output river_stripes.png
```

By default, the first and last years are taken from the workbook. To plot a shorter period, for example 2000–2020, use:

```bash
python water_quality_stripes.py "example_data.xlsx" --start-year 2000 --end-year 2020 --output river_stripes.pdf
```
Figures can be saved as **PNG, PDF or SVG** by changing the output file extension. If no output name is supplied, the script creates `water_quality_stripes.png` in the working directory. See sample below. 

![River Thame Water Quality Stripes](./River%20Thame%20Water%20Quality%20Stripes.png)

## Interpretation and treatment of missing data

- The same concentration colour categories are used for every river. Their numerical boundaries are defined in `NUTRIENTS` in the script, and the individual colour codes are in `PALETTES`.
- The legend beneath each panel gives selected concentration values. The line is an annual concentration record, **not a fitted statistical trend**.
- A missing concentration appears as a **white stripe** and a break in that nutrient's line. A year absent from the spreadsheet is treated in the same way. No missing values are interpolated.
- If a nutrient has no observations at all, a future update will display "No data available" in that panel; **this feature has not yet been incorporated into the main release script**.
- Years do not need to be consecutive or sorted, but they must be whole numbers and cannot be duplicated. Invalid or negative concentrations cause an error rather than being silently plotted.
- A value exactly on a colour boundary is placed in the **higher concentration category**. This convention is tested in the accompanying test script.
- The script can display years outside the available record, but these appear as missing data, **not forecasts**.

## Example datasets and tests

We have tested the code using:

- **River Thame (2009–2023):** UKCEH Thames Initiative data.
- **River Aire (1980–2024):** Environment Agency data, as used in the accompanying paper.

These are the two example datasets provided with the repository. Additional tests check the treatment of missing observations, duplicate years and concentrations at the boundaries between colour categories.

Run the tests using:

```bash
python -m unittest -v test_water_quality_stripes
```

The output figures generated from the example datasets are shown earlier in this README.

## Associated paper

Bowes, M. J. and co-authors. *Water Quality Stripes: Visualising Long-Term Trends in River Nutrient Status for Policy and Public Communication*. Manuscript submitted to **Environmental Research Communications**.

The full reference and DOI will be added once the paper is published.

## Using the code with other datasets

The code can be adapted for other river monitoring datasets, subject to the repository licence. The original study used Environment Agency water quality records. Anyone wishing to share their own data alongside the code should first check the relevant data licence and redistribution conditions.

If the approach is applied to other water quality parameters, different colour scales and concentration categories may be needed. We recommend checking these carefully rather than assuming that the categories developed for the three nutrients in this study are appropriate for other determinands.

## Water Quality Stripes Portal

Explore and visualise long-term river nutrient concentrations through the interactive [Water Quality Stripes Portal](https://connect-apps.ceh.ac.uk/water_quality_stripes/), developed by [Wilson Chan](https://www.ceh.ac.uk/staff/wilson-chan) at the UK Centre for Ecology & Hydrology (UKCEH).

## Developer

The Water Quality Stripes Python code was developed by [Mike Bowes](https://www.ceh.ac.uk/staff/mike-bowes) at the UK Centre for Ecology & Hydrology (UKCEH).

## Licence

This project is distributed under the terms of the GNU General Public License.
See the `LICENSE` file for the complete licence terms.

## Acknowledgements

We would like to thank the Environment Agency for producing and supplying the long term water quality datasets, and the many people who have provided opinion on the most effective ways of presenting these water quality stripes. This work is funded by the ‘Co-Centre for Climate + Biodiversity + Water Programme’ funded by Science Foundation Ireland (SFI), Northern Ireland’s Department of Agriculture, Environment and Rural Affairs (DAERA) and UK Research and Innovation (UKRI) (22/CC/11103; NE/Y006496/1). 
