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
- `models/model_testing.ipynb`: Trains and compares a baseline, Ridge, Random Forest, and GRU, logging accuracy plus training time and memory.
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

Run the download and Parquet steps above first, then open `models/model_testing.ipynb` and run all cells. In VS Code, choose the `.venv` interpreter as the notebook kernel.

It builds features from past prices and volume, predicts the next trading day's % change, splits by date (70/15/15), and compares four models against each other on MAE, RMSE, and directional accuracy. It also records training time and peak memory for each model, so the results show what extra compute buys.

Outputs go to `data/model_output/`. To compare hardware, re-run the notebook on EC2 with `RUN_LABEL` changed (for example `"ec2-m5large"`) so the results files don't overwrite each other.
