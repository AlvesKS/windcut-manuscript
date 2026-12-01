script_arg <- grep("^--file=", commandArgs(FALSE), value = TRUE)
stopifnot(length(script_arg) == 1L)
manuscript_dir <- dirname(dirname(normalizePath(sub("^--file=", "", script_arg))))
out_dir <- file.path(manuscript_dir, "data")
out_file <- file.path(out_dir, "blastwheat_case_study.rds")
if (file.exists(out_file) && !"--refresh-power" %in% commandArgs(TRUE)) {
  cached <- readRDS(out_file)
  stopifnot(nrow(cached$assessments) == 143L, nrow(cached$weather) == 4147L,
            !anyDuplicated(cached$weather[c("case_id", "date")]),
            all(table(cached$weather$case_id) == 29L))
  message("Using the archived NASA POWER cache generated at ", cached$generated_at,
          ". No network request made. Use --refresh-power only to create a new snapshot.")
  quit(status = 0)
}
library(nasapower)

load_blastwheat <- function() {
  pkg_path <- system.file(package = "r4pde")
  if (!nzchar(pkg_path)) {
    stop("The r4pde package is required to access BlastWheat.", call. = FALSE)
  }

  data_db <- file.path(pkg_path, "data", "Rdata")
  env <- new.env(parent = emptyenv())
  lazyLoad(data_db, envir = env)
  get("BlastWheat", envir = env)
}

dir.create(out_dir, recursive = TRUE, showWarnings = FALSE)

blast <- load_blastwheat()

required_cols <- c(
  "heading", "inc_mean", "latitude", "longitude",
  "study", "location", "state", "year"
)

complete <- stats::complete.cases(blast[, required_cols])

assessments <- blast[complete, required_cols]
assessments$heading <- as.Date(assessments$heading, format = "%d-%m-%Y")
assessments <- assessments[!is.na(assessments$heading), ]
assessments$case_id <- paste0("BW", seq_len(nrow(assessments)))
assessments$outbreak <- as.integer(assessments$inc_mean >= 20)
assessments$heading_time <- as.POSIXct(assessments$heading, tz = "UTC")
assessments$weather_start <- assessments$heading - 14
assessments$weather_end <- assessments$heading + 14

fetch_case_weather <- function(row) {
  weather <- nasapower::get_power(
    community = "ag",
    pars = c("T2M", "T2M_MAX", "T2M_MIN", "RH2M", "PRECTOTCORR"),
    temporal_api = "daily",
    lonlat = c(row$longitude, row$latitude),
    dates = c(as.character(row$weather_start), as.character(row$weather_end))
  )

  data.frame(
    case_id = row$case_id,
    study = row$study,
    time = as.POSIXct(weather$YYYYMMDD, tz = "UTC"),
    date = as.Date(weather$YYYYMMDD),
    daily_mean_temp = weather$T2M,
    daily_max_temp = weather$T2M_MAX,
    daily_min_temp = weather$T2M_MIN,
    daily_mean_rh = weather$RH2M,
    daily_rain = weather$PRECTOTCORR,
    stringsAsFactors = FALSE
  )
}

weather_rows <- vector("list", nrow(assessments))
for (i in seq_len(nrow(assessments))) {
  message("Fetching NASA POWER weather for BlastWheat case ", i, " of ", nrow(assessments))
  weather_rows[[i]] <- fetch_case_weather(assessments[i, ])
}

weather <- do.call(rbind, weather_rows)

# The original published code uses conditions such as days >= -7 & days <= 0.
# windcut uses an exclusive upper bound internally, so the relative_end values
# below are one day after the last displayed/included day where needed.
windows <- data.frame(
  relative_start = c(-14, -7, 1, 8),
  relative_end = c(-7, 1, 8, 15),
  width = c(7, 8, 7, 7),
  label = c("wb2", "wb1", "wa1", "wa2"),
  published_interval = c("-14 to -8", "-7 to 0", "1 to 7", "8 to 14"),
  biological_label = c(
    "Second week before heading",
    "First week before/through heading",
    "First week after heading",
    "Second week after heading"
  ),
  stringsAsFactors = FALSE
)
attr(windows, "reference_col") <- "heading_time"

saveRDS(
  list(
    source = "BlastWheat from r4pde; weather reconstructed from NASA POWER",
    generated_at = Sys.time(),
    assessments = assessments,
    weather = weather,
    windows = windows,
    required_cols = required_cols,
    complete_metadata_rows = nrow(assessments),
    original_rows = nrow(blast)
  ),
  out_file
)

message("Saved ", out_file)
