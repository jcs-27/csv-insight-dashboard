# csv-insight-dashboard

A Python CLI tool that turns any CSV file into a single, self-contained HTML dashboard — summary statistics, missing-value breakdowns, distribution histograms, categorical breakdowns, and a correlation heatmap — with no manual charting required.

Point it at a CSV, get back one `report.html` you can open in a browser, email, or drop into a portfolio.

## Why I built this

I've spent time building KPI dashboards in Google Looker and doing data analytics work, and I kept wanting a fast, no-setup way to get a first look at a new dataset — before deciding what a "real" dashboard should look like. This project is that first look, automated: no manual chart building, no spreadsheet wrangling, just a CSV in and a dashboard out. It's also a small showcase of writing production-style Python — separated concerns, custom exceptions, tests — rather than a single throwaway script.

## What it does

- Loads any CSV and profiles it: row/column counts, data types, missing values
- Generates a summary-statistics table for every numeric column (count, mean, std, min/max, quartiles)
- Plots a distribution histogram for each numeric column
- Plots a top-values bar chart for each categorical/text column
- Renders a correlation heatmap across numeric columns (when there are 2+)
- Outputs everything as **one HTML file** with charts embedded as base64 images — no separate image files, no broken links if you move it

## Project structure

```
csv-insight-dashboard/
├── main.py                     # CLI entry point
├── csv_insight/
│   ├── analyzer.py             # CSV loading + statistical profiling
│   ├── charts.py                # matplotlib chart generation (base64 PNGs)
│   ├── report.py                # HTML report assembly
│   └── exceptions.py           # custom error types
├── tests/
│   └── test_analyzer.py        # unit tests for the profiling logic
├── examples/
│   └── sample_sales_data.csv   # demo dataset to try immediately
└── output/                     # generated reports land here (gitignored)
```

## Setup

Requires Python 3.9+.

```bash
git clone https://github.com/<your-username>/csv-insight-dashboard.git
cd csv-insight-dashboard
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

Try it immediately on the included sample data:

```bash
python main.py examples/sample_sales_data.csv
```

This writes a report to `output/report.html`. Open it in any browser.

**Custom output path and title:**

```bash
python main.py path/to/your_data.csv --output output/my_report.html --title "Q3 Sales Review"
```

**Options:**

| Flag | Description | Default |
|------|-------------|---------|
| `input_csv` | Path to the CSV file to analyze (required) | — |
| `-o`, `--output` | Where to write the HTML report | `output/report.html` |
| `-t`, `--title` | Title shown at the top of the report | Derived from the filename |

## Running the tests

```bash
pip install pytest
pytest tests/ -v
```

Tests cover the core profiling logic: correct shape detection, numeric vs. categorical column classification, missing-value calculation, summary statistics, and handling of empty datasets.

## Design notes

- **Single-file output.** Charts are embedded as base64 PNGs directly in the HTML rather than saved as separate image files, so the report never breaks when moved or shared.
- **Separated concerns.** `analyzer.py` (statistics), `charts.py` (visualization), and `report.py` (HTML assembly) don't know about each other's internals — each could be swapped out or reused independently (e.g. the analyzer could back a future API endpoint).
- **Custom exceptions.** `csv_insight/exceptions.py` defines specific error types instead of relying on generic exceptions, so the CLI can give clear, actionable error messages instead of raw tracebacks.
- **Capped chart count.** Wide datasets (many columns) don't produce an unreadable wall of charts — generation is capped per chart type.

## Possible extensions

- Support Excel (`.xlsx`) input alongside CSV
- Add an interactive mode using Plotly instead of static matplotlib images
- Add a `--columns` flag to restrict analysis to specific columns
- Package as a pip-installable CLI (`pip install csv-insight-dashboard`)

## License

MIT
