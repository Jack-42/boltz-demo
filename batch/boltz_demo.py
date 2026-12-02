#!/usr/bin/env python
"""Batch version of interactive/boltz_demo.ipynb.

End-to-end: pull a sequence from UniProt -> run Boltz (single-sequence /
no MSA server) -> plot confidence metrics (pLDDT, PAE).

Note: this uses `msa: empty` (single-sequence mode). Boltz's own docs advise
against this for production accuracy, but it removes the network dependency on
the MSA server and is fine for a quick demo.

Example:
    python boltz_demo.py --uniprot-id P61626 --out-path output
"""

import argparse
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display in batch
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


# Backstop for any warning banners PYTHONWARNINGS doesn't catch
NOISE_PATTERN = re.compile(
    r"FutureWarning|UserWarning|DeprecationWarning|warnings\.warn\(|"
    r"tensorboardX|newer than your current Lightning version"
)


def fetch_sequence(uniprot_id):
    """Fetch the amino acid sequence for a UniProt accession."""
    fasta_url = f"https://rest.uniprot.org/uniprotkb/{uniprot_id}.fasta"
    fasta_text = urllib.request.urlopen(fasta_url).read().decode()

    # strip the header line, join the sequence lines
    sequence = "".join(line.strip() for line in fasta_text.splitlines()[1:])
    if not sequence:
        raise RuntimeError(f"No sequence returned for UniProt ID {uniprot_id}")

    print(f"Fetched {uniprot_id}: {len(sequence)} residues")
    print(sequence)
    return sequence


def write_input_yaml(sequence, input_yaml):
    """Write the Boltz YAML input for a single protein chain."""
    yaml_content = f"""version: 1
sequences:
  - protein:
      id: A
      sequence: {sequence}
      msa: empty
"""
    input_yaml.write_text(yaml_content)
    print(yaml_content)
    return input_yaml


def run_boltz(input_yaml, out_dir, extra_args=()):
    """Run `boltz predict`, streaming its log with warning noise filtered out."""
    cmd = [
        "boltz", "predict", str(input_yaml),
        "--out_dir", str(out_dir),
        *extra_args,
    ]
    print("Running:", " ".join(cmd), flush=True)

    # Suppress Python-level deprecation/user warnings
    env = os.environ.copy()
    env["PYTHONWARNINGS"] = "ignore"

    proc = subprocess.Popen(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env,
    )
    for line in proc.stdout:
        if not NOISE_PATTERN.search(line):
            print(line, end="", flush=True)
    proc.wait()

    if proc.returncode != 0:
        raise RuntimeError(f"boltz predict failed with exit code {proc.returncode}")
    print("\n✓ Boltz prediction complete")


def locate_outputs(out_dir):
    """Find the structure and confidence files Boltz wrote.

    Boltz nests outputs under
    `out_dir/boltz_results_<input_name>/predictions/<input_name>/...` — use glob
    rather than hardcoding, since exact folder naming can shift slightly between
    versions.
    """
    def first(pattern):
        try:
            return next(out_dir.rglob(pattern))
        except StopIteration:
            raise RuntimeError(f"No file matching {pattern!r} under {out_dir}") from None

    cif_file = first("*_model_0.cif")
    plddt_file = first("plddt_*_model_0.npz")
    pae_file = first("pae_*_model_0.npz")

    print("Structure:  ", cif_file)
    print("pLDDT:      ", plddt_file)
    print("PAE:        ", pae_file)
    return cif_file, plddt_file, pae_file


def plot_plddt(plddt_file, uniprot_id, figures_dir, dpi=150):
    """Plot per-residue pLDDT confidence."""
    plddt_npz = np.load(plddt_file)
    print("Available arrays:", plddt_npz.files)

    # grab the first (only) array in the file — key name has shifted across boltz versions
    plddt = plddt_npz[plddt_npz.files[0]].squeeze()
    if plddt.max() <= 1.0:
        plddt = plddt * 100  # normalize to 0-100 scale like AlphaFold convention

    fig, ax = plt.subplots(figsize=(8, 3))
    ax.plot(plddt, color="#1f77b4")
    ax.axhspan(90, 100, color="blue", alpha=0.1)
    ax.axhspan(70, 90, color="cyan", alpha=0.1)
    ax.axhspan(50, 70, color="yellow", alpha=0.1)
    ax.axhspan(0, 50, color="orange", alpha=0.1)
    ax.set_xlabel("Residue index")
    ax.set_ylabel("pLDDT")
    ax.set_title(f"Per-residue confidence — UniProt {uniprot_id}")
    ax.set_ylim(0, 100)
    fig.tight_layout()

    plddt_fig_file = figures_dir / f"plddt_{uniprot_id}.png"
    fig.savefig(plddt_fig_file, dpi=dpi)
    plt.close(fig)
    print(f"Saved pLDDT plot to {plddt_fig_file}")
    return plddt_fig_file


def plot_pae(pae_file, uniprot_id, figures_dir, dpi=150):
    """Plot the Predicted Aligned Error matrix."""
    pae_npz = np.load(pae_file)
    print("Available arrays:", pae_npz.files)

    pae = pae_npz[pae_npz.files[0]].squeeze()

    fig, ax = plt.subplots(figsize=(5, 5))
    im = ax.imshow(pae, cmap="Greens_r", vmin=0, vmax=pae.max())
    ax.set_xlabel("Residue")
    ax.set_ylabel("Residue")
    ax.set_title("Predicted Aligned Error (Å)")
    fig.colorbar(im, ax=ax, label="Expected error (Å)")
    fig.tight_layout()

    pae_fig_file = figures_dir / f"pae_{uniprot_id}.png"
    fig.savefig(pae_fig_file, dpi=dpi)
    plt.close(fig)
    print(f"Saved PAE plot to {pae_fig_file}")
    return pae_fig_file


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-u", "--uniprot-id", default="P61626",
        help="UniProt accession to predict (default: %(default)s, human lysozyme C)",
    )
    parser.add_argument(
        "-o", "--out-path", type=Path, default=Path("output"),
        help="Directory for all outputs (default: %(default)s)",
    )
    parser.add_argument(
        "--figures-dir", type=Path, default=None,
        help="Directory for figures (default: <out-path>/figures)",
    )
    parser.add_argument(
        "--predictions-dir", type=Path, default=None,
        help="Directory for Boltz predictions (default: <out-path>/out)",
    )
    parser.add_argument(
        "--sequence", default=None,
        help="Use this sequence instead of fetching it from UniProt",
    )
    parser.add_argument(
        "--dpi", type=int, default=150, help="Figure resolution (default: %(default)s)",
    )
    parser.add_argument(
        "--no-figures", action="store_true", help="Skip the confidence plots",
    )
    parser.add_argument(
        "--skip-predict", action="store_true",
        help="Reuse existing predictions instead of re-running Boltz",
    )
    parser.add_argument(
        "boltz_args", nargs="*", metavar="-- BOLTZ_ARG",
        help="Extra args forwarded to `boltz predict` (e.g. -- --devices 2)",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    out_path = args.out_path
    figures_dir = args.figures_dir or out_path / "figures"
    predictions_dir = args.predictions_dir or out_path / "out"

    out_path.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    # 1. Pull sequence from UniProt and write Boltz YAML input
    sequence = args.sequence or fetch_sequence(args.uniprot_id)
    input_yaml = write_input_yaml(sequence, out_path / "input.yaml")

    # 2. Run Boltz
    if args.skip_predict:
        print(f"--skip-predict: reusing predictions under {predictions_dir}")
    else:
        run_boltz(input_yaml, predictions_dir, args.boltz_args)

    # 3. Locate output files
    cif_file, plddt_file, pae_file = locate_outputs(predictions_dir)

    # 4. Confidence metrics
    if args.no_figures:
        print("--no-figures: skipping plots")
    else:
        plot_plddt(plddt_file, args.uniprot_id, figures_dir, dpi=args.dpi)
        plot_pae(pae_file, args.uniprot_id, figures_dir, dpi=args.dpi)

    print(f"\n✓ Done. Structure: {cif_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
