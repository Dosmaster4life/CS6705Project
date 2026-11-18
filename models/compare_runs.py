"""Compare model accuracy and compute cost across runs on different hardware.

Reads every models/results/results_<target>_<label>.csv and prints, for each target, one row per model
with train time, peak memory, and accuracy for each run label side by side. Optionally estimates the
dollar cost of one training run from the instance's hourly price.

Usage (from the project root):
    uv run python models/compare_runs.py
    uv run python models/compare_runs.py --price ec2-m5large=0.096   # hourly USD; check current AWS pricing
"""
import argparse
from pathlib import Path

import pandas as pd

RESULTS = Path(__file__).resolve().parent / "results"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--price", nargs="*", default=[], metavar="LABEL=USD_PER_HOUR",
                        help="hourly price per run label, e.g. ec2-m5large=0.096 (local runs are treated as $0)")
    args = parser.parse_args()
    prices = {k: float(v) for k, v in (p.split("=") for p in args.price)}

    files = sorted(RESULTS.glob("results_*.csv"))
    if not files:
        raise SystemExit("No results found. Run models/run_experiments.py first.")
    df = pd.concat((pd.read_csv(f) for f in files), ignore_index=True)
    df["usd_per_run"] = df["train_sec"] / 3600 * df["run"].map(prices).fillna(0.0)
    df = df[~df["model"].str.startswith("Baseline")]

    # The comparison is only fair if every run saw the same data.
    for target, g in df.groupby("target_mode"):
        if g["data_md5"].nunique() > 1:
            print(f"WARNING [{target}]: runs used different data ({g.groupby('run')['data_md5'].first().to_dict()}), "
                  "so accuracy and cost are not directly comparable.")

    hw = df.drop_duplicates("run").set_index("run")[["hw_cpu", "hw_logical_cores", "hw_ram_gb", "hw_gpu"]]
    print("Hardware per run:\n", hw.to_string(), "\n")

    value_cols = ["train_sec", "train_peak_mb", "predict_sec", "test_MAE", "usd_per_run"]
    wide = df.pivot_table(index=["target_mode", "model"], columns="run", values=value_cols, sort=False)
    wide = wide.swaplevel(axis=1).sort_index(axis=1, level=0, sort_remaining=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 50)
    print(wide.round(5).to_string())

    # Cost by model across targets: the cost of a model barely depends on what it predicts.
    # Only targets that every run covers are averaged, so runs are compared on equal work.
    common = set.intersection(*(set(g["target_mode"]) for _, g in df.groupby("run")))
    cost = (df[df["target_mode"].isin(common)].groupby(["run", "model"])
              [["train_sec", "train_peak_mb", "predict_sec", "usd_per_run"]].mean().round(5))
    print(f"\nAverage cost per model across {len(common)} shared target(s):\n", cost.to_string())

    out = RESULTS / "cost_summary.csv"
    cost.reset_index().to_csv(out, index=False)
    print(f"\nSaved {out.name}")


if __name__ == "__main__":
    main()
