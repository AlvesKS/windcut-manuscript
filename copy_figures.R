source_dir <- file.path(".quarto", "_freeze", "index", "figure-html")
target_dir <- file.path("_manuscript", "index_files", "figure-html")

if (dir.exists(source_dir)) {
  dir.create(target_dir, recursive = TRUE, showWarnings = FALSE)
  figures <- list.files(source_dir, pattern = "\\.png$", full.names = TRUE)
  if (length(figures) > 0) {
    invisible(file.copy(figures, target_dir, overwrite = TRUE))
  }
}

figs_source_dir <- "figs"
figs_target_dir <- file.path("_manuscript", "figs")

if (dir.exists(figs_source_dir)) {
  figures <- list.files(figs_source_dir, pattern = "\\.png$", full.names = TRUE, recursive = TRUE)
  if (length(figures) > 0) {
    relative_figures <- list.files(figs_source_dir, pattern = "\\.png$", full.names = FALSE, recursive = TRUE)
    targets <- file.path(figs_target_dir, relative_figures)
    invisible(vapply(dirname(targets), dir.create, logical(1), recursive = TRUE, showWarnings = FALSE))
    invisible(file.copy(figures, targets, overwrite = TRUE))
  }
}
