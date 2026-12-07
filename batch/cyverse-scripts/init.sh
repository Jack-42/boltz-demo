#!/bin/bash
# note that this init.sh script is intended for use with a CyVerse batch application (batch-cli)
# if you are running this codebase elsewhere, you do not need to use this script 

# make script fail loudly if it hits an error
# helpful for debugging
set -euox pipefail

# 1) load the code from GitHub
git clone https://github.com/Jack-42/boltz-demo.git

# 2) create & activate environment
conda create -f boltz-demo/environment.yml -y
conda activate boltz
