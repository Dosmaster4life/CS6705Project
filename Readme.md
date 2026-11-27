# Stock Data Pipeline

Applied Cloud Computing 6705 final project

**Team:** Jeffery Hatch, Skyler Turner, Fred Walter

Code and scripts for collecting stock data, processing it in AWS, comparing models, and building a Streamlit dashboard.

## Nov 15 - Proposal

- [X] Write Proposal - Completed together by team
- [X] Submit proposal - Completed together by team
- [ ] Get project and budget approved - Waiting on grading

## Nov 22 - Report 1

- [x] Set up initial README and folder structure - Jeffery Hatch
- [x] Added stock download script and stocks.txt - Jeffery Hatch
- [x] Added initial requirements.txt and .gitignore - Jeffery Hatch (dependencies now live in pyproject.toml and uv.lock)
- [x] Added local CSV cleaning and Parquet conversion scripts - Jeffery Hatch
- [x] Downloaded 10 years of daily data for 10 stocks/ETFs (25,140 rows) with the scripts - Jeffery Hatch
- [x] Create VPC, Internet Gateway, public subnet, and route table - Fred Walter
- [x] Create initial security group - Fred Walter
- [x] Create initial S3 bucket - Fred Walter
- [x] Launched/setup m5.large EC2 with Amazon Linux 2023 and encrypted storage - Jeffery Hatch
- [x] Configured IP-restricted SSH access and tested connection from my Mac - Jeffery Hatch
- [x] Added security group rule for EC2 Instance Connect browser access so that its easier to remote in from any location - Jeffery Hatch
- [x] Wrote SSH connection instructions for the team - Jeffery Hatch
- [x] Create raw and processed S3 buckets - Skyler Turner
- [x] Test the local Parquet conversion - Skyler Turner
- [x] Configure EC2 IAM permissions for S3 access (attached EMR_EC2_DefaultRole to the instance) - Skyler Turner
- [x] Upload CSV files to S3 - Skyler Turner
- [x] Create Glue IAM role and start the Glue ETL job - Skyler Turner
- [x] Migrate to uv with a lockfile and pinned Python 3.13 - Skyler Turner
- [x] Submit report 1

## Nov 29 - Report 2

- [x] Finish Glue ETL and save Parquet files to processed S3 bucket - Skyler Turner
- [x] Query the processed data with Athena - Jeffery Hatch
- [x] Create model features from historical prices and volume (local notebook) - Skyler Turner
- [x] Calculate the next trading day's percentage change for the prediction target (local notebook; the final target is 5-day volatility, see Model Decision) - Skyler Turner
- [x] Split data by date into training, validation, and test sets (local notebook) - Skyler Turner
- [x] Train Linear Regression model(s) (Ridge, local notebook) - Skyler Turner
- [x] Train Random Forest model(s) (local notebook) - Skyler Turner
- [x] Choose model settings using the validation data (local notebook) - Skyler Turner
- [x] Compare both models against predicting no change, using MAE and RMSE on the test set (local notebook) - Skyler Turner
- [x] Save models and predictions (saved locally, not in S3 yet) - Skyler Turner
- [x] Test more targets (5- and 20-day returns, absolute return, 5-day volatility) and keep a record of every run - Skyler Turner
- [x] Add a GRU model and track training time, memory, and cost for every model - Skyler Turner
- [x] Run the model cost test on EC2 and compare it with the local run - Skyler Turner
- [x] Choose the model and target for the full pipeline: 5-day volatility (`vol_5d`) with the GRU, see Model Decision - Skyler Turner
- [x] Add GRU checkpoint, test prediction, per-stock metric, and latest forecast exports - Jeffery Hatch
- [x] Run the volatility experiment and verify exported files - Jeffery Hatch
- [x] Build and test the local Streamlit dashboard - Jeffery Hatch
- [x] Add boto3 and Streamlit dependencies - Jeffery Hatch
- [x] Launch Streamlit on EC2 and verified browser access using saved price data and model outputs - Jeffery Hatch
- [x] Run Glue Crawler and check tables in the Data Catalog - Jeffery Hatch
- [x] Add Athena query permissions to the EC2 role - Jeffery Hatch
- [x] Connect Streamlit to Athena and test historical prices - Jeffery Hatch
- [x] Save an Athena query for stock prices over different time ranges - Fred Walter
- [ ] Train and save the final `vol_5d` GRU and its predictions for the dashboard
- [x] Add daily stock data updates - Fred Walter -> setup lambda function to run Monday through Friday after the market close (if the cloud is running I guess.. )
- [x] Configure Streamlit to start automatically when EC2 boots - Jeffery Hatch
- [x] Schedule the daily pipeline - Fred Walter - set an EventBridge trigger
- [ ] Test the full pipeline
- [ ] Submit report 2

## Optional Stretch goals if we have time

- [ ] Compare different training windows
- [x] Try another model (GRU) - Skyler Turner
- [ ] Simulate trades with the same starting budget for each model
- [ ] Compare simulated trading results against buying and holding

## Dec 3 - Presentation

- [ ] Finish slides
- [ ] Record presentation
- [ ] Update README with team contributions

## Model Decision

**The full pipeline will predict 5-day realized volatility (`vol_5d`) with the GRU.**

- **Target:** the standard deviation of daily returns over the next 5 trading days, for each of the 10 symbols.
- **Model:** a small GRU (one layer, 32 hidden units) over the last 20 trading days of features (lagged returns, rolling mean and volatility, volume ratio, high-low range), trained with early stopping on validation loss. The training code is in `models/model_testing.ipynb` (`TARGET_MODE = "vol_5d"`).

Why:

- The volatility models improved on their baselines more than the return models in these experiments. On daily and multi-day returns, every model was within about 1% of the baseline (R² near 0). On `vol_5d`, every model beat the baseline clearly.
- **The GRU was the most accurate on `vol_5d`.** Test MAE was 0.00876, 24% below the best baseline (0.01152, the train mean), with R² 0.357. Ridge was 20.3% below the baseline and Random Forest 20.5% below, so the GRU is about 4.5% better than Ridge.
- **It is cheap to run.** On an m5.large it trains in about 5 seconds (about $0.0001 per run) and predicts in about 0.06 seconds. See the cost test results below.

Caveats:

- The proposal used next-day returns; the dashboard now uses 5-day volatility.
- These results cover one test window and one random seed. Ridge is the simple fallback and is only slightly less accurate.
- The model is pooled across all 10 symbols, so its error is dominated by the most volatile stocks (for example TSLA and NVDA).
- Volatility forecasts do not give a direction, so the optional trading simulation would not use this model.

## Files

- `ingestion/download_data.py`: Download daily stock data and save CSV files locally.
- `stocks.txt`: Stock symbols to download.
- `etl/process_data.py`: Local CSV cleaning and Parquet conversion for testing before implementing the Glue job.
- `models/model_testing.ipynb`: Trains and compares a baseline, Ridge, Random Forest, and GRU for a chosen target, logging accuracy plus training time and memory.
- `models/run_experiments.py`: Runs the notebook for every target and saves each executed notebook and results table.
- `models/compare_runs.py`: Compares accuracy, cost, and estimated dollars across runs on different hardware.
- `models/experiments/`, `models/results/`: The record of tests run so far.
- `scripts/ec2_cost_test.sh`: One-command cost test for an EC2 instance.
- `dashboard/app.py`: Streamlit dashboard for prices, predictions, forecasts, and model results.
- `dashboard/data_sources.py`: Load and validate price data from local Parquet or Athena.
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

## Run the Dashboard

    uv run streamlit run dashboard/app.py

Local mode reads `data/processed/stock_prices.parquet`. Model predictions and results are loaded from `data/model_output/`.

## Streamlit on EC2

Historical prices use local Parquet or Athena. Predictions and model results use saved files on EC2.

From the project folder on my Mac I ran this command to zip the files needed:

    zip -r "$HOME/Downloads/cs6705-dashboard-test.zip" dashboard infra pyproject.toml uv.lock .python-version data/processed/stock_prices.parquet data/model_output -x "*/__pycache__/*"

Upload the ZIP to `s3://cs6705-stocks-873-processed/dashboard-test/`.

Start stock-pipeline and connect through EC2 Instance Connect. Run these on EC2:

    sudo dnf install -y unzip
    mkdir -p "$HOME/cs6705-dashboard-test"
    cd "$HOME/cs6705-dashboard-test"
    aws s3 cp s3://cs6705-stocks-873-processed/dashboard-test/cs6705-dashboard-test.zip /tmp/cs6705-dashboard-test.zip --region us-west-2
    unzip -o /tmp/cs6705-dashboard-test.zip

Installed uv(not needed unless we made a new instance that didn't have it installed):

    curl -LsSf https://astral.sh/uv/install.sh | sh

Start the dashboard:

        export PATH="$HOME/.local/bin:$PATH"
        uv sync --locked

Add Custom TCP port 8501 with source My IP to the instance's security group. Open `http://CURRENT_PUBLIC_IP:8501`.

Follow the automatic startup instructions below. After restarting EC2, use its current public IP address.

### Start the dashboard automatically

The startup configuration is saved in `infra/stock-dashboard.service`.
It uses `/home/ec2-user/cs6705-dashboard-test` as the project folder.

With the dashboard dependencies installed, run these commands from the project root on EC2:

```bash
sudo cp infra/stock-dashboard.service /etc/systemd/system/stock-dashboard.service
sudo systemctl daemon-reload
sudo systemctl enable --now stock-dashboard
sudo systemctl status stock-dashboard --no-pager
```

The dashboard starts when EC2 boots and keeps running after the terminal closes. I did this to automate the startup since i had to keep running commands in the terminal every time I closed the terminal or restarted the EC2 instance. EC2 must still be running to access it.

After updating the dashboard code:

```bash
sudo systemctl restart stock-dashboard
```

To check errors replace 40 with however many entries you want to check:

```bash
sudo journalctl -u stock-dashboard -n 40 --no-pager
```

## Athena

Select Athena under Price data, then enter:

- Database: `cs6705_stocks`
- Table: `stock_prices`
- Query results location: `s3://cs6705-stocks-873-processed/athena-results/`

Click Refresh prices. Predictions and model results use saved files on EC2.

Crawler: `cs6705-stock-crawler`, using `cs6705-glue-role` and the processed bucket's `stock_prices/` folder.

EC2 role: `EMR_EC2_DefaultRole`, with inline policy `StockDashboardAthenaQueries` for the `primary` workgroup.

The inline policy is saved in `infra/stock-dashboard-athena.json`. It is applied to `EMR_EC2_DefaultRole` as `StockDashboardAthenaQueries`.

## Glue ETL Job

`etl/glue_job.py` is the Spark version of `etl/process_data.py`. It reads the CSVs from `s3://cs6705-stocks-873-raw/prices/`, applies the same cleaning rules, and writes one Parquet file to `s3://cs6705-stocks-873-processed/stock_prices/`. Its output matches the local Parquet file exactly (25,120 rows).

Glue console setup:

- Job name `cs6705-stock-etl`, type Spark, Python 3, worker type G.1X, 2 workers, 10 minute timeout, no retries, job bookmark disabled.
- IAM role `cs6705-glue-role`, created in IAM with the `AWSGlueServiceRole` and `AmazonS3FullAccess` policies. The lab has no pre-made Glue role, so we created one. `AmazonS3FullAccess` is broader than needed; a production setup would limit it to the two buckets.
- The instance profile attached to the EC2 instance is `EMR_EC2_DefaultRole`, the only one the lab provides. It gives the instance read and write access to the S3 buckets.

To change the job, edit `etl/glue_job.py`, paste the new version into the job's Script tab, save, and run. Re-running replaces the old output.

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

- Daily and multi-day return models showed little improvement over the baselines in these experiments: every model was within about 1% of the baseline, and R² was roughly 0.
- Volatility is: on `vol_5d`, MAE is about 20% below baseline for Ridge and Random Forest and about 24% below for the GRU (R² 0.31 to 0.36). On `absret_1d` the improvement is about 8%.
- The GRU costs far more than Ridge (about 12 s and 58 MB vs. about 0.01 s and 0.5 MB locally) for a small accuracy gain on volatility.

### Cost test on EC2

Re-running the same experiments on an EC2 instance shows what each model costs on cloud hardware. Accuracy should be identical to the local run when the data is identical (the results files include a data fingerprint, and `compare_runs.py` warns if it differs). Training time and memory will differ.

1. Commit your changes first, so the scripts are in the zip.
2. Get the code onto the instance through S3, so no GitHub token is needed. On your laptop, from the project folder (PowerShell), zip the committed code, then upload `cs6705-repo.zip` to the processed bucket under `model-test/` using the S3 console:

       git archive --format=zip --output="$env:TEMP\cs6705-repo.zip" HEAD

   Then on the instance (open it with EC2 Instance Connect):

       aws s3 cp s3://cs6705-stocks-873-processed/model-test/cs6705-repo.zip .
       sudo dnf install -y unzip
       mkdir CS6705Project && cd CS6705Project && unzip ../cs6705-repo.zip

3. Still on the instance, copy the data produced by the Glue job from the processed bucket. This also checks that the Glue output works as the model input:

       mkdir -p data/processed
       aws s3 cp s3://cs6705-stocks-873-processed/stock_prices/ /tmp/stock_prices/ --recursive --exclude "_SUCCESS"
       cp /tmp/stock_prices/part-*.parquet data/processed/stock_prices.parquet

   The results include a data fingerprint, and the comparison script warns if it differs from the local run.

4. On the instance, run the test. It installs uv and the locked dependencies, then runs every experiment and prints the comparison. The label records which machine it was; change it for other instance types:

       bash scripts/ec2_cost_test.sh ec2-m5large

   Use `--targets return_1d vol_5d` after the label for a shorter run. Set `HOURLY_PRICE=<usd>` to use a different instance's price for the cost estimate (the default 0.096 is m5.large on-demand in us-east-1; check current pricing).

5. Send the results back through S3. On the instance, zip the EC2 results and upload the zip:

       sudo dnf install -y zip
       cd models
       zip -r ec2-results.zip results/*_ec2-m5large.csv experiments/ec2-m5large
       aws s3 cp ec2-results.zip s3://cs6705-stocks-873-processed/model-test/ec2-results.zip
       cd ..

   Then on your laptop, download `model-test/ec2-results.zip` from the processed bucket in the S3 console, unzip it into the project's `models/` folder, and compare:

       uv run python models/compare_runs.py --price local=0 ec2-m5large=0.096

6. Stop the instance when you're done.

Timing varies from run to run (the same GRU training took 10 to 14 seconds locally), so treat differences under about 30% as noise, or repeat the run a few times.

### Cost test results (EC2 m5.large vs. local)

All five targets were run on an m5.large (2 vCPU, 8 GB, Amazon Linux 2023) and on the local machine (16 cores, 51 GB RAM, no GPU). Both used the same Glue-produced data (identical data fingerprint). Test accuracy is identical on both machines, so only cost differs. Dollar cost is training time at $0.096 per hour (m5.large on-demand, us-east-1), and excludes start-up and idle time.

Average over the five targets:

| Model | Local training time | EC2 training time | EC2 cost per run | EC2 cost for all 5 targets |
|---|---|---|---|---|
| Ridge | 0.01 s | 0.01 s | about $0 | about $0 |
| Random Forest | 8.2 s | 60.5 s | $0.0016 | $0.0081 |
| GRU | 12.1 s | 7.9 s | $0.0002 | $0.0011 |

- **Random Forest scales with cores.** It was 7.4x slower on 2 vCPUs than on 16 cores, close to the 8x difference in core count, because its trees are built in parallel. A larger instance should speed it up roughly in proportion (not tested).
- **The GRU was faster on EC2**, even though both machines trained for exactly the same number of epochs, so it is faster per epoch. A likely cause is thread overhead on the 16-core machine for such a small model, but we did not confirm this.
- **Which model is "expensive" depends on the hardware.** Locally the GRU is the slowest model. On the 2-vCPU instance, Random Forest is by far the slowest.
- **Memory is not the constraint.** Every model peaks under about 80 MB from what our tests showed for every modal. Peak memory is measured as growth in the process's memory, so small differences between machines are not meaningful.
- **Timing is noisy.** Random Forest on EC2 was steady (56 to 65 s), but GRU time varied from 4 to 12 s across targets because early stopping ran 9 to 19 epochs.

What this means for choosing a model:

- Random Forest trained slower than Ridge, but had slightly lower test MAE on volatility.
- For return targets, the models performed similarly to the baseline. Ridge had the shortest training time.
- **For `vol_5d`**, the GRU was the most accurate (MAE 0.00876 vs. 0.00917 and 0.00919 for Random Forest and Ridge, about 4.5% better) and still costs about $0.0001 per run on EC2. These results cover one test window and one random seed.
- **At this scale, compute cost is not the deciding factor**: retraining every model daily would cost well under a dollar a month. The choice rests on accuracy and simplicity.

The raw results are in `models/results/` and the executed notebooks are in `models/experiments/ec2-m5large/`. To reproduce the comparison table:

    uv run python models/compare_runs.py --price local=0 ec2-m5large=0.096