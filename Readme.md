# Stock Data Pipeline

Applied Cloud Computing 6705 final project

**Team:** Jeffery Hatch, Skyler Turner, Fred Walter

Code and scripts for collecting stock data, processing it in AWS, comparing models, and building a Streamlit dashboard.

## Nov 15 - Proposal
- [X] Write Proposal -  Completed together by team
- [X] Submit proposal - Completed together by team
- [ ] Get project and budget approved - Waiting on grading

## Nov 22 - Report 1

- [x] Set up initial README and folder structure - Jeffery Hatch
- [x] Add stock download script and stocks.txt - Jeffery Hatch
- [x] Add initial requirements.txt and .gitignore - Jeffery Hatch
- [x] Add local CSV cleaning and Parquet conversion script - Jeffery Hatch
- [x] Download 10 years of daily data for 10 stocks/ETFs (25,140 rows) - Jeffery Hatch
- [x] Create VPC, Internet Gateway, public subnet, and route table - Fred Walter
- [x] Create initial security group - Fred Walter
- [x] Create initial S3 bucket - Fred Walter
- [x] Launch m5.large EC2 with Amazon Linux 2023 and encrypted storage - Jeffery Hatch
- [x] Configure IP-restricted SSH access and test connection from Mac - Jeffery Hatch
- [x] Add security group rule for EC2 Instance Connect browser access - Jeffery Hatch
- [x] Write connection instructions for the team - Jeffery Hatch
- [ ] Create raw and processed S3 buckets
- [ ] Test the local Parquet conversion
- [ ] Configure EC2 IAM permissions for S3 access
- [ ] Upload CSV files to S3
- [ ] Start Glue ETL job
- [ ] Submit report 1

## Nov 29 - Report 2

- [ ] Finish Glue ETL and save Parquet files to processed S3 bucket
- [ ] Run Glue Crawler and check tables in the Data Catalog
- [ ] Query the processed data with Athena
- [ ] Create model features from historical prices and volume
- [ ] Calculate the next trading day's percentage change for the prediction target
- [ ] Split data by date into training, validation, and test sets
- [ ] Train Linear Regression model(s)
- [ ] Train Random Forest model(s)
- [ ] Choose model settings using the validation data
- [ ] Compare both models against predicting no change, using MAE and RMSE on the test set
- [ ] Save models and predictions
- [ ] Connect Streamlit to Athena and show historical prices, predicted vs. actual changes, and model results
- [ ] Deploy the dashboard on EC2
- [ ] Add daily stock data updates
- [ ] Schedule the daily pipeline
- [ ] Test the full pipeline
- [ ] Submit report 2

## Optional Stretch goals if we have time

- [ ] Compare different training windows
- [ ] Try another model
- [ ] Simulate trades with the same starting budget for each model
- [ ] Compare simulated trading results against buying and holding
- [ ] Stretch goal: start the Glue ETL job

## Dec 3 - Presentation

- [ ] Finish slides
- [ ] Record presentation
- [ ] Update README with team contributions

## Files

- `ingestion/download_data.py`: Download daily stock data and save CSV files locally.
- `stocks.txt`: Stock symbols to download.
- `etl/process_data.py`: Local CSV cleaning and Parquet conversion for testing before implementing the Glue job.
- `models/model_testing.ipynb`: Trains and compares a baseline, Ridge, Random Forest, and GRU for a chosen target, logging accuracy plus training time and memory.
- `models/run_experiments.py`: Runs the notebook for every target and saves each executed notebook and results table.
- `models/compare_runs.py`: Compares accuracy, cost, and estimated dollars across runs on different hardware.
- `models/experiments/`, `models/results/`: The record of tests run so far.
- `scripts/ec2_cost_test.sh`: One-command cost test for an EC2 instance.
- `dashboard/app.py`: Planned Streamlit dashboard.
- `pyproject.toml`: Project dependencies.
- `uv.lock`: Exact locked versions of every dependency, so everyone gets the same environment. Commit it; don't edit it by hand.
- `.python-version`: Pins Python 3.13 for uv.
- `.gitignore`: Exclude credentials, local data, and generated files.

## Setup

This project uses [uv](https://docs.astral.sh/uv/) and Python 3.13 (pinned in `.python-version`). uv downloads the right Python for you, so you don't need to install it separately.

Install uv (once):

    # Mac/Linux
    curl -LsSf https://astral.sh/uv/install.sh | sh

    # Windows (PowerShell)
    powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

Then, from the project folder:

    uv sync

This downloads Python 3.13 if needed, creates `.venv/`, and installs the exact versions in `uv.lock`. Run it again after pulling changes to `pyproject.toml` or `uv.lock`.

Run any script through uv, with no activation needed:

    uv run python etl/process_data.py

Or activate the environment and use `python` directly:

    # Mac/Linux
    source .venv/bin/activate

    # Windows (PowerShell)
    .venv\Scripts\Activate.ps1

On Linux (including EC2), `uv sync` automatically installs the smaller CPU-only build of PyTorch. Windows and Mac use the standard builds.

### Adding or updating a dependency

    uv add <package>

This updates both `pyproject.toml` and `uv.lock`. Commit both files.

## Download Data

Put stock symbols in `stocks.txt`, one per line.

    uv run python ingestion/download_data.py

Saves CSVs to `data/raw/`. Existing files for those stocks are replaced.

## Convert to Parquet

    uv run python etl/process_data.py

Reads the CSVs in `data/raw/`, cleans them, and saves `data/processed/stock_prices.parquet`.

## Model Comparison

`models/model_testing.ipynb` trains and compares a baseline, Ridge, Random Forest, and a GRU on the same features and the same date split (70/15/15, with a gap at each boundary so multi-day targets can't leak across it). It records MAE, RMSE, out-of-sample R², training time, and peak memory for every model, so the results show both accuracy and what the extra compute costs.

The target is set by `TARGET_MODE` in the notebook's setup cell:

| `TARGET_MODE` | Predicts | Baselines |
|---|---|---|
| `return_1d` | Next trading day's % change | predict 0%, train mean |
| `return_5d`, `return_20d` | % change over the next 5 / 20 trading days | predict 0%, train mean |
| `absret_1d` | Next trading day's absolute % change | persistence (yesterday's move), train mean |
| `vol_5d` | Realized volatility over the next 5 trading days | persistence (trailing volatility), train mean |

Run the download and Parquet steps above first, then open the notebook and run all cells. In VS Code, choose the `.venv` interpreter as the notebook kernel.

### Record of tests

Every target has been run once and kept as a record:

- `models/experiments/local/model_testing_<target>.ipynb`: the executed notebook with all outputs.
- `models/results/results_<target>_<label>.csv`: the results table (accuracy, cost, hardware, and a fingerprint of the data used).

To re-run all of them (about 5 minutes locally), or just some:

    uv run python models/run_experiments.py
    uv run python models/run_experiments.py --targets return_1d vol_5d

Findings from the local run (test set, compared with the best baseline chosen on validation):

- Daily and multi-day returns are not predictable: every model is within about 1% of the baseline, and R² is roughly 0.
- Volatility is: on `vol_5d`, MAE is about 20% below baseline for Ridge and Random Forest and about 24% below for the GRU (R² 0.31 to 0.36). On `absret_1d` the improvement is about 8%.
- The GRU costs far more than Ridge (about 12 s and 58 MB vs. about 0.01 s and 0.5 MB locally) for a small accuracy gain on volatility.

### Cost test on EC2

Re-running the same experiments on an EC2 instance shows what each model costs on cloud hardware. Accuracy should be identical to the local run when the data is identical (the results files include a data fingerprint, and `compare_runs.py` warns if it differs). Training time and memory will differ.

1. Commit and push your changes first, so the scripts exist on the instance.
2. On the instance, get the project (the repo is private, so use a personal access token or copy the folder with `scp`):

       sudo dnf install -y git
       git clone https://github.com/Dosmaster4life/CS6705Project.git
       mkdir -p CS6705Project/data/processed

3. From your laptop, copy the exact same data file that the local run used, rather than re-downloading it, since Yahoo data changes daily:

       scp -i <key.pem> data/processed/stock_prices.parquet ec2-user@<instance-public-ip>:CS6705Project/data/processed/

4. On the instance, run the test. It installs uv and the locked dependencies, then runs every experiment and prints the comparison. The label records which machine it was; change it for other instance types:

       cd CS6705Project
       bash scripts/ec2_cost_test.sh ec2-m5large

   Use `--targets return_1d vol_5d` after the label for a shorter run. Set `HOURLY_PRICE=<usd>` to use a different instance's price for the cost estimate (the default 0.096 is m5.large on-demand in us-east-1; check current pricing).

5. Copy the results back to your laptop and compare:

       scp -i <key.pem> ec2-user@<instance-public-ip>:CS6705Project/models/results/results_*_ec2-m5large.csv models/results/
       scp -i <key.pem> -r ec2-user@<instance-public-ip>:CS6705Project/models/experiments/ec2-m5large models/experiments/
       uv run python models/compare_runs.py --price local=0 ec2-m5large=0.096

6. Stop the instance when you're done.

Timing varies from run to run (the same GRU training took 10 to 14 seconds locally), so treat differences under about 30% as noise, or repeat the run a few times.
