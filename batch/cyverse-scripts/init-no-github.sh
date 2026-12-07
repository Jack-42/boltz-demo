#!/bin/bash
# note that this script is intended for use with a CyVerse batch application (batch-cli)
# if you are running this codebase elsewhere, you do not need to use this script 
#
# Unlike init.sh, this script works without relying on GitHub
# However, the code is expected to be uploaded as an input folder (you shouldn't need to change INPUT_DIR or CODE_DIR)

# make script fail loudly if it hits an error
# helpful for debugging
set -euox pipefail

# 1) Define path to code (uploaded to analysis as input folder)
INPUT_DIR="./inputs"
CODE_DIR="${INPUT_DIR}/boltz-demo"

# 2) create & activate environment
conda create -f $CODE_DIR/environment.yml -y
conda activate boltz
