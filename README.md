# windcut: manuscript analyses

This repository reproduces the wheat blast case study in *windcut: Engineering predictors from environmental time series for inference and prediction in plant pathology*, by Kaique S. Alves and Emerson M. Del Ponte. The manuscript source, literature, and historical analyses are not part of this repository.

## Reproduce the analysis

To read the notebook without running R, download [`analysis.html`](analysis.html) and open it in a browser.

1. Install [R 4.6.0](https://cran.r-project.org/) and [Quarto](https://quarto.org/). Open R in the repository root.
2. Restore the R dependencies and install the exact windcut build supplied here:

   ```r
   renv::restore(prompt = FALSE)
   install.packages("vendor/windcut_0.2.1.tar.gz", repos = NULL, type = "source")
   ```

   The first restore needs internet access and may compile packages from source. Use the R build tools for your platform (Rtools on Windows) if binaries are unavailable.

3. Open a terminal in the repository root and render:

   ```sh
   quarto render analysis.qmd --to html
   ```

Open `analysis.html`. The notebook explains the analysis and writes the data figures under `figs/main/` and the computed results under `data/`. The FDA permutation tests can take a few minutes. Figure 1 is generated separately from the Python and JSON sources in `figs/workflow/`; see the notebook's **Saved outputs** section.

The supplied windcut source archive is MIT-licensed. Its SHA-256 is `63cdf747a78f8da99089b72f344703f7dd0568656da7f90b0a74832c21a28f8e`. The archive is separate from `renv.lock`, which pins the other R dependencies.

## Input data

The notebook reads the existing `data/blastwheat_case_study.rds` snapshot without downloading or refreshing inputs. The disease records are from De Cól, Coelho, and Del Ponte (2024), distributed as [`BlastWheat`](https://emdelponte.github.io/r4pde/reference/BlastWheat.html) in the MIT-licensed [r4pde package](https://emdelponte.github.io/r4pde/).

The daily weather estimates were retrieved on 11 May 2026 from the Prediction Of Worldwide Energy Resources (POWER) project at NASA Langley Research Center, funded by NASA's Earth Science Division. See [NASA POWER's referencing guide](https://power.larc.nasa.gov/docs/referencing/). This snapshot is the input for our demonstration and is not the original authors' weather input. The [preparation script](data-raw/prepare-blastwheat-case-study.R) can check the cache. A refresh, which requires additional packages and network access, would produce a new snapshot rather than reproduce this one.
