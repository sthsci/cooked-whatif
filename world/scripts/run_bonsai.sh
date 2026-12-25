#!/usr/bin/env bash
# Reconstruct the Bonsai tree of all 3,424 universities in the world pool with the official Bonsai code, then lay it
# out for the atlas with Bonsai-scout's layout.
#
#   BONSAI_DIR=/path/to/Bonsai-data-representation PYTHON=/path/to/venv/bin/python [NP=4] scripts/run_bonsai.sh
#
# Bonsai: de Groot, Morillo Leonardo, Pachkov & van Nimwegen, "Bonsai: Tree representations for
# distortion-free visualization and exploratory analysis of single-cell omics data",
# https://github.com/dhdegroot/Bonsai-data-representation (CC BY-NC 4.0). Install as in its README:
#   git clone https://github.com/dhdegroot/Bonsai-data-representation && pip install -r requirements.txt
# NP > 1 runs it on NP cores through MPI (needs mpi4py and an MPI installation); NP=1 (default) uses one core.
#
# Input (written by `python3 -I scripts/bonsai_world.py prep`): data/bonsai_input/
#   features.txt             the 11 space measures x 3,424 universities, z-scored, capped at +-3, weighted by block
#   standard_deviations.txt  matching error bars (0.1 measured, 0.5 estimated, 5.0 missing, 0.1 to 1 for retraction rates; times the same weights)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
: "${BONSAI_DIR:?set BONSAI_DIR to a clone of Bonsai-data-representation}"
PY="${PYTHON:-python3}"
NP="${NP:-1}"
# one thread per process, so NP processes use NP cores (NumPy's BLAS would otherwise start a thread per core in each)
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-1}" OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}" MKL_NUM_THREADS="${MKL_NUM_THREADS:-1}"
IN="$HERE/data/bonsai_input"
OUT="$HERE/data/bonsai_output"
mkdir -p "$OUT"
cd "$BONSAI_DIR"
"$PY" bonsai/create_config_file.py \
  --new_yaml_path "$OUT/bonsai_config.yaml" \
  --dataset world_universities \
  --data_folder "$IN" \
  --filenames_data features.txt,standard_deviations.txt \
  --results_folder "$OUT" \
  --input_is_sanity_output False \
  --zscore_cutoff -1 \
  --rescale_by_var False \
  --use_knn 15 \
  --nnn_n_randommoves 300 \
  --nnn_n_randomtrees "$(( NP > 4 ? NP : 4 ))" \
  --UB_ellipsoid_size 1.0 \
  --verbose True
if [ "$NP" -gt 1 ]; then
  mpiexec -n "$NP" "$PY" -m mpi4py bonsai/bonsai_main.py --config_filepath "$OUT/bonsai_config.yaml" --step all
else
  "$PY" bonsai/bonsai_main.py --config_filepath "$OUT/bonsai_config.yaml" --step all
fi
git -C "$BONSAI_DIR" log -1 --format='Bonsai commit %H (%cd)' > "$OUT/bonsai_version.txt"
echo "tree: $(ls -d "$OUT"/final_bonsai* | tail -1)"
cd "$HERE"
BONSAI_DIR="$BONSAI_DIR" "$PY" -I scripts/bonsai_world.py post
