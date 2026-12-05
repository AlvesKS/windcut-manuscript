# windcut: manuscript analyses

This notebook accompanies *windcut: Engineering environmental predictors for the study of plant disease epidemics*, by Kaique S. Alves and Emerson M. Del Ponte. Using wheat blast as a case study, it shows how to construct predictors from daily weather records using window-pane analysis and functional data analysis (FDA), and how to check predictors for redundancy.

## Read the analysis

**[Download the illustrated notebook (HTML)](https://github.com/AlvesKS/windcut-manuscript/raw/refs/heads/main/analysis.html)** and open it in your browser. The code, figures and results are shown together. You do not need R to read it.

## Run it yourself

1. [Download the repository as a ZIP](https://github.com/AlvesKS/windcut-manuscript/archive/refs/heads/main.zip) and extract it, or clone it with Git. Use the folder containing `analysis.qmd` for the steps below.
2. Install [R](https://cran.r-project.org/) (we used 4.6.0) and [Quarto](https://quarto.org/). Start R in that folder and run:

   ```r
   renv::restore(prompt = FALSE)
   install.packages("vendor/windcut_0.2.1.tar.gz", repos = NULL, type = "source")
   ```

   The first command restores the R packages used in the paper and requires internet access. The second installs the exact version of *windcut* used in the analysis. If R needs to compile dependencies, install the build tools for your platform (Rtools on Windows).

3. In a **terminal** in the same folder, run:

   ```sh
   quarto render analysis.qmd --to html
   ```

Open the resulting `analysis.html` in your browser. The notebook saves the analysis figures in `figs/main/` and the computed results in `data/`. Figure 1 is a workflow diagram; its [Python script and source files](figs/workflow/) are separate from the statistical analyses.

## Where the data come from

The wheat blast records were published by [De Cól, Coelho and Del Ponte (2024)](https://doi.org/10.1094/PDIS-11-23-2513-RE) and are distributed as [`BlastWheat` in the *r4pde* package](https://emdelponte.github.io/r4pde/reference/BlastWheat.html). We retrieved daily weather estimates from [NASA POWER](https://power.larc.nasa.gov/docs/referencing/) on 11 May 2026 for this demonstration. These are not the original authors' weather files.

To reproduce the paper, use the [included case-study data](data/blastwheat_case_study.rds). The notebook reads this file directly; there is no need to download weather data again.

<details>
<summary>Reproducibility details</summary>

The [preparation script](data-raw/prepare-blastwheat-case-study.R) documents how the input file was built. Refreshing it creates a new snapshot. [`renv.lock`](renv.lock) records the R dependencies; the MIT-licensed [*windcut* 0.2.1 source archive](vendor/windcut_0.2.1.tar.gz) is supplied separately (SHA-256: `63cdf747a78f8da99089b72f344703f7dd0568656da7f90b0a74832c21a28f8e`).

</details>
