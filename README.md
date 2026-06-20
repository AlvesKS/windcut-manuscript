# Windcut manuscript

Quarto source for the manuscript **Windcut: An R package for window-based feature engineering of environmental time series**.

The manuscript text is in `index.qmd`. The documented, reproducible analysis used to generate cached tables, data summaries, and figures is in `analysis.qmd`.

## Render

Render the manuscript with:

```powershell
quarto render
```

Regenerate analysis objects and figures before rendering the manuscript with:

```powershell
quarto render analysis.qmd
quarto render
```

During local development, `analysis.qmd` first looks for a development copy of the `windcut` package using the `WINDCUT_PACKAGE_DIR` environment variable and common neighbouring directories. If no local package source is found, it loads the installed `windcut` package.

Example local setup:

```powershell
$env:WINDCUT_PACKAGE_DIR = "D:\windcut"
quarto render analysis.qmd
quarto render
```

## Cached data

The `data/` directory contains cached manuscript objects needed for reproducible rendering, including the wheat blast case-study weather histories and the derived manuscript result object. The preparation script for the wheat blast cache is in `data-raw/prepare-blastwheat-case-study.R`.
