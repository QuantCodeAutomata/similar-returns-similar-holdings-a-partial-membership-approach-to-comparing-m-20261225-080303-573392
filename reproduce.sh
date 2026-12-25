#!/usr/bin/env bash
# Runs the tests and every experiment from the repository root.
set -euo pipefail
cd "$(dirname "$0")"

export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1

python -m pytest
for experiment in 1 2 3 4 5 6 7 8 9 10; do
    python -m "exp.exp${experiment}"
done
