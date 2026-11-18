#!/usr/bin/env bash
# Run the model cost test on an EC2 instance (tested target: Amazon Linux 2023, x86_64).
#
# Usage, from the project root on the instance:
#   bash scripts/ec2_cost_test.sh                                  # label ec2-m5large, all targets
#   bash scripts/ec2_cost_test.sh ec2-m5xlarge                     # different instance -> different label
#   bash scripts/ec2_cost_test.sh ec2-m5large --targets return_1d vol_5d
#
# Optional: HOURLY_PRICE=0.096 bash scripts/ec2_cost_test.sh      # on-demand USD/hour, used for the cost estimate.
#           Check the current price for your instance type and region; 0.096 is m5.large in us-east-1.
#
# Needs data/processed/stock_prices.parquet to exist. For a fair comparison with the local run, copy the same
# file from your laptop (see the README) instead of re-downloading, because Yahoo data changes daily.
set -euo pipefail

LABEL="${1:-ec2-m5large}"
[ $# -gt 0 ] && shift
PRICE="${HOURLY_PRICE:-0.096}"

cd "$(dirname "$0")/.."

echo "== Instance =="
echo "label:  $LABEL"
echo "cpus:   $(nproc)"
echo "memory: $( (free -h 2>/dev/null || true) | awk '/Mem:/ {print $2}')"
echo

if ! command -v uv >/dev/null 2>&1; then
    echo "== Installing uv =="
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi

echo "== Installing dependencies (exact versions from uv.lock) =="
uv sync --frozen

if [ ! -f data/processed/stock_prices.parquet ]; then
    echo "ERROR: data/processed/stock_prices.parquet not found." >&2
    echo "Copy it from your laptop (README: 'Cost test on EC2') or run the download and ETL scripts first." >&2
    exit 1
fi

echo "== Running experiments =="
uv run python -W ignore models/run_experiments.py --label "$LABEL" "$@"

echo "== Comparison =="
uv run python models/compare_runs.py --price "local=0" "$LABEL=$PRICE"

echo
echo "Done. Copy models/results/ and models/experiments/$LABEL/ back to your laptop (see README)."
