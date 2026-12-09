#!/usr/bin/env bash
# Reconstruct the Bonsai tree of universities in mainland China, Taiwan, South Korea, Hong Kong and Macau with the official Bonsai code.
#
#   BONSAI_DIR=/path/to/Bonsai-data-representation PYTHON=/path/to/venv/bin/python scripts/run_bonsai.sh
#
# Bonsai: de Groot, Morillo Leonardo, Pachkov & van Nimwegen, "Bonsai: Tree representations for
# distortion-free visualization and exploratory analysis of single-cell omics data",
# https://github.com/dhdegroot/Bonsai-data-representation (CC BY-NC 4.0). Install as in its README:
#   git clone https://github.com/dhdegroot/Bonsai-data-representation && pip install -r requirements.txt
#
# Input (written by `python3 scripts/analyse.py prepare`): data/bonsai_input/
#   features.txt             13 features x 689 institutions, z-scored
#   standard_deviations.txt  matching error bars (sampling error, assumption allowance, 5.0 where imputed)
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
: "${BONSAI_DIR:?set BONSAI_DIR to a clone of Bonsai-data-representation}"
PY="${PYTHON:-python3}"
IN="$HERE/data/bonsai_input"
OUT="$HERE/data/bonsai_output"
mkdir -p "$OUT"
cd "$BONSAI_DIR"
"$PY" bonsai/create_config_file.py \
  --new_yaml_path "$OUT/bonsai_config.yaml" \
  --dataset east_asia_universities \
  --data_folder "$IN" \
  --filenames_data features.txt,standard_deviations.txt \
  --results_folder "$OUT" \
  --input_is_sanity_output False \
  --zscore_cutoff -1 \
  --rescale_by_var False \
  --use_knn 15 \
  --nnn_n_randommoves 300 \
  --nnn_n_randomtrees 4 \
  --UB_ellipsoid_size 1.0 \
  --verbose True
"$PY" bonsai/bonsai_main.py --config_filepath "$OUT/bonsai_config.yaml" --step all
git -C "$BONSAI_DIR" log -1 --format='Bonsai commit %H (%cd)' > "$OUT/bonsai_version.txt"
echo "done: $(ls -d "$OUT"/final_bonsai* | tail -1)"
