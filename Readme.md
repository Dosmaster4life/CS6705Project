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
- `models/model_testing.ipynb`: Planned notebook to train and compare models.
- `dashboard/app.py`: Planned Streamlit dashboard.
- `requirements.txt`: Python dependencies.
- `.gitignore`: Exclude credentials, local data, and generated files.

## Setup (Mac/Linux)

Install Python 3.13, then run from the project folder:

    python3.13 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

When opening a new terminal:

    source .venv/bin/activate

## Download Data

Put stock symbols in `stocks.txt`, one per line.

    python ingestion/download_data.py

Saves CSVs to `data/raw/`. Existing files for those stocks are replaced.

## Convert to Parquet

    python etl/process_data.py

Reads the CSVs in `data/raw/`, cleans them, and saves `data/processed/stock_prices.parquet`.