#!/bin/bash
# intended for use with a CyVerse batch application (batch-cli) where init.sh is run first

uniprot_id="P61626"
out_path="output"
figures_dir="output/figures"
predictions_dir="output/out"
dpi=300

python3 boltz-demo/batch/boltz_demo.py --uniprot-id $uniprot_id \
--out-path $out_path \
--figures-dir $figures_dir \
--predictions-dir $predictions_dir \
--dpi $dpi
