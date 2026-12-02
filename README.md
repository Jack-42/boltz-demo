# Boltz Structure Prediction Demo

A simple demo using [Boltz-2](https://github.com/jwohlwend/boltz) to predict the structure of a protein sequence pulled from UniProt.

The demo comes in two flavors:

- [`interactive/`](interactive/): a Jupyter notebook to step through by hand
- [`batch/`](batch/): a command-line script for non-interactive runs (e.g. on a cluster or CyVerse)

## Setup

Install the environment with conda:

```bash
conda create -f environment.yml && conda activate boltz
```

## Interactive

Launch Jupyter and run [`boltz_demo.ipynb`](interactive/boltz_demo.ipynb) top to bottom:

```bash
jupyter notebook interactive/boltz_demo.ipynb
```

Outputs (input YAML, predicted structure, etc) are written to the `output/` directory.

## Batch

Run [the script](batch/boltz_demo.py) directly, passing a UniProt accession:

```bash
python batch/boltz_demo.py --uniprot-id P61626 --out-path output
```

Run `python batch/boltz_demo.py --help` for all options.

### CyVerse

[`batch/cyverse-scripts/`](batch/cyverse-scripts/) has init/run scripts for a CyVerse batch application (batch-cli). Run an init script first, then the matching run script:

- [`init.sh`](batch/cyverse-scripts/init.sh) / [`run.sh`](batch/cyverse-scripts/run.sh): clone this repo from GitHub, then run the demo
- [`init-no-github.sh`](batch/cyverse-scripts/init-no-github.sh) / [`run-no-github.sh`](batch/cyverse-scripts/run-no-github.sh): use a copy of the repo uploaded as an input folder (`./inputs/boltz-demo`) instead of cloning it

You don't need these scripts if you're running somewhere other than CyVerse.
