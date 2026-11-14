# Stock Data Pipeline

Applied Cloud Computing 6705 final project

**Team:** Jeffery Hatch, Skyler Turner, Fred Walter

Code and scripts for collecting stock data, processing it in AWS, comparing models, and building a Streamlit dashboard.

## Nov 15 - Proposal

- [X] Submit proposal - Completed together by team
- [ ] Get project and budget approved

## Nov 22 - Report 1

- [x] Set up initial README and folder structure - Jeffery Hatch
- [x] Add stock download script and stocks.txt - Jeffery Hatch
- [x] Add initial requirements.txt and .gitignore - Jeffery Hatch
- [ ] Set up AWS infrastructure
- [ ] Download historical stock data
- [ ] Upload CSV files to S3
- [ ] Start Glue ETL job
- [ ] Submit report 1

## Nov 29 - Report 2

- [ ] Finish Glue ETL and save processed data as Parquet
- [ ] Set up Glue Data Catalog and Athena queries
- [ ] Train Linear Regression and Random Forest models
- [ ] Compare results against a no-change baseline
- [ ] Deploy Streamlit dashboard
- [ ] Submit report 2

## Dec 3 - Presentation

- [ ] Finish slides
- [ ] Record presentation
- [ ] Update README with team contributions

## Files

- `ingestion/download_data.py`: Download daily stock data and save CSV files locally.
- `stocks.txt`: Stock symbols to download.
- `etl/process_data.py`: Planned script to clean data and save it as Parquet.
- `models/model_testing.ipynb`: Planned notebook to train and compare models.
- `dashboard/app.py`: Planned Streamlit dashboard.
- `requirements.txt`: Python dependencies.
- `.gitignore`: Exclude credentials, local data, and generated files.
## Download Stock Data

Add the stocks you want to `stocks.txt`, one symbol per line.

Run from the project folder:

    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python ingestion/download_data.py

CSV files are saved in `data/raw/`.