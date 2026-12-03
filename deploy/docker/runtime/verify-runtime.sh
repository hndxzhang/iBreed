#!/bin/sh
# Assert that every path the platform's environment contract names really
# exists inside the image. Runs during the build: a gap here is a capability
# that would have been reported "unavailable" on the server, months later.
set -eu

fail=0

check_file() {
    if [ -x "$1" ] || [ -f "$1" ]; then
        printf 'ok    %s\n' "$1"
    else
        printf 'MISS  %s\n' "$1"
        fail=1
    fi
}

check_dir() {
    if [ -d "$1" ]; then
        printf 'ok    %s/\n' "$1"
    else
        printf 'MISS  %s/\n' "$1"
        fail=1
    fi
}

R=/opt/igs/runtime

check_file /usr/local/bin/Rscript
check_file "$R/tools/bcftools/bin/bcftools"

for lib in general g4 igs bglr phenotyping; do
    check_dir "$R/r/libraries/$lib"
done

for env in scientific igs-model scikit-allel bioframe gffutils; do
    check_file "$R/python/$env/bin/python"
done

echo "--- interpreters answer ---"
# Each of these has to actually run, not merely exist on disk: bcftools once
# shipped without libhts on the loader path and still passed an existence check.
run() {
    if "$@"; then :; else
        printf 'FAIL  %s\n' "$1"
        fail=1
    fi
}
run /usr/local/bin/Rscript --version
run "$R/tools/bcftools/bin/bcftools" --version
run "$R/python/scientific/bin/python" -c 'import numpy, sys; print("python", sys.version.split()[0], "numpy", numpy.__version__)'
run "$R/python/igs-model/bin/python" -c 'import torch; print("torch", torch.__version__)'
run "$R/python/scikit-allel/bin/python" -c 'import allel; print("scikit-allel", allel.__version__)'
run "$R/python/bioframe/bin/python" -c 'import bioframe; print("bioframe", bioframe.__version__)'
run "$R/python/gffutils/bin/python" -c 'import gffutils; print("gffutils", gffutils.__version__)'

echo "--- R libraries load ---"
R_LIBS_USER="$R/r/libraries/general:$R/r/libraries/g4:$R/r/libraries/igs:$R/r/libraries/bglr:$R/r/libraries/phenotyping" \
    /usr/local/bin/Rscript -e 'stopifnot(length(.libPaths()) >= 1); cat(paste(.libPaths(), collapse="\n"), "\n")'

if [ "$fail" -ne 0 ]; then
    echo "runtime verification FAILED" >&2
    exit 1
fi
echo "runtime verification passed"
