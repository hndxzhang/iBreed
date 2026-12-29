# Install one of the platform's R library trees from a package manifest.
#
#   Rscript install-r.R <library-dir> <package-list-file>
#
# The Windows install resolved these packages from CRAN source. Here we take
# the Posit Package Manager binary builds for the container's own distribution,
# which are the same package versions compiled ahead of time, so the install
# does not spend an hour compiling and the resulting library is usable as-is.
#
# If a package cannot be loaded afterwards the script exits non-zero: a missing
# R dependency must fail the image build, never surface later as a scientific
# tool that quietly reports "unavailable".

args <- commandArgs(trailingOnly = TRUE)
if (length(args) < 2L) {
  stop("usage: install-r.R <library-dir> <package-list-file>")
}

lib <- args[[1]]
manifest <- args[[2]]

dir.create(lib, recursive = TRUE, showWarnings = FALSE)

codename <- Sys.getenv("IGS_DISTRO_CODENAME", unset = "noble")
repos <- c(CRAN = sprintf(
  "https://packagemanager.posit.co/cran/__linux__/%s/latest", codename
))

# Posit Package Manager decides between a binary and a source build from the
# HTTP User-Agent. R's default agent does not identify the platform, so PPM
# falls back to source and every package gets compiled here — an hour of CPU
# for a library the server only has to load. Announcing the exact platform makes
# PPM serve the prebuilt binary.
options(
  repos = repos,
  Ncpus = max(1L, parallel::detectCores()),
  HTTPUserAgent = sprintf(
    "R/%s R (%s)",
    getRversion(),
    paste(getRversion(), R.version$platform, R.version$arch, R.version$os)
  )
)
options(timeout = max(1800, getOption("timeout")))

packages <- readLines(manifest, warn = FALSE)
packages <- trimws(packages)
packages <- packages[nzchar(packages) & !startsWith(packages, "#")]

cat(sprintf("[%s] %d packages -> %s\n", basename(lib), length(packages), lib))

missing <- packages[!vapply(
  packages,
  function(p) requireNamespace(p, lib.loc = lib, quietly = TRUE),
  logical(1)
)]

if (length(missing)) {
  # type = "binary" is rejected outright on Linux. Posit's Linux channel works
  # differently: the URL still looks like a source tarball, but when the request
  # carries the platform User-Agent set above, the tarball that comes back is
  # already built and R merely unpacks it. So the plain source call is correct
  # here — what matters is the agent, which is set once at the top.
  install.packages(
    missing,
    lib = lib,
    repos = repos,
    dependencies = NA,
    quiet = FALSE
  )
}

# Namespaces can load from a partially written library; re-check from a clean
# session view by asking for the package version explicitly.
still_missing <- character(0)
for (p in packages) {
  ok <- tryCatch(
    {
      suppressWarnings(
        utils::packageVersion(p, lib.loc = lib)
      )
      TRUE
    },
    error = function(e) FALSE
  )
  if (!ok) still_missing <- c(still_missing, p)
}

if (length(still_missing)) {
  cat("MISSING PACKAGES:\n")
  cat(paste0("  ", still_missing, collapse = "\n"), "\n")
  quit(status = 1L)
}

cat(sprintf("[%s] ok, %d packages present\n", basename(lib), length(packages)))
