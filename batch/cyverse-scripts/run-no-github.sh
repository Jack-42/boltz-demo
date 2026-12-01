#!/bin/bash
# intended for use with a CyVerse batch application (batch-cli) where init-no-github.sh is run first

INPUT_DIR="./inputs"
CODE_DIR="${INPUT_DIR}/boltz-demo"

uniprot_id="P61626"
out_path="output"
figures_dir="output/figures"
predictions_dir="output/out"
dpi=300

python3 $CODE_DIR/batch/boltz_demo.py --uniprot-id $uniprot_id \
--out-path $out_path \
--figures-dir $figures_dir \
--predictions-dir $predictions_dir \
--dpi $dpi
