"""Run models/model_testing.ipynb once per target and keep a record of every run.

For each target this saves:
  models/experiments/<label>/model_testing_<target>.ipynb   the executed notebook, with all outputs
  models/results/results_<target>_<label>.csv                the results table (small, committed to git)

The label names the machine the run happened on ("local", "ec2-m5large", ...), so the same
experiments can be re-run on different hardware and compared with models/compare_runs.py.

Usage (from the project root):
    uv run python models/run_experiments.py                       # all targets, label "local"
    uv run python models/run_experiments.py --label ec2-m5large   # on EC2
    uv run python models/run_experiments.py --targets return_1d vol_5d
"""
import argparse
import os
import shutil
import warnings
from pathlib import Path

import nbformat
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ALL_TARGETS = ["return_1d", "return_5d", "return_20d", "absret_1d", "vol_5d"]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--label", default="local", help="name of the machine/run, used in file names")
    parser.add_argument("--targets", nargs="+", default=ALL_TARGETS, choices=ALL_TARGETS)
    args = parser.parse_args()

    warnings.filterwarnings("ignore")
    if not (ROOT / "data" / "processed" / "stock_prices.parquet").exists():
        raise SystemExit("Missing data/processed/stock_prices.parquet. Run the download and ETL scripts first.")

    notebook_dir = HERE / "experiments" / args.label
    results_dir = HERE / "results"
    notebook_dir.mkdir(parents=True, exist_ok=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    for target in args.targets:
        print(f"[{args.label}] running {target} ...", flush=True)
        os.environ["TARGET_MODE"] = target      # the notebook kernel inherits these
        os.environ["RUN_LABEL"] = args.label

        nb = nbformat.read(HERE / "model_testing.ipynb", as_version=4)
        NotebookClient(nb, timeout=3600, kernel_name="python3",
                       resources={"metadata": {"path": str(HERE)}}).execute()

        nbformat.write(nb, notebook_dir / f"model_testing_{target}.ipynb")
        shutil.copy(ROOT / "data" / "model_output" / f"results_{target}_{args.label}.csv", results_dir)
        print(f"[{args.label}] {target} done", flush=True)

    print(f"\nExecuted notebooks: {notebook_dir.relative_to(ROOT)}\nResults tables:     {results_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
