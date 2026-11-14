# Stock Data Pipeline

Applied Cloud Computing 6705 final project

**Team:** Jeffery Hatch, Skyler Turner, Fred Walter

Code and scripts for collecting stock data, processing it in AWS, comparing models, and building a Streamlit dashboard.

## Nov 15 - Proposal

- [X] Submit proposal - Completed together by team
- [ ] Get project and budget approved

## Nov 22 - Report 1

- [x] Set up initial README and folder structure for Github - Jeffery Hatch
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

- `ingestion/download_data.py`: Download stock data and upload CSV files to S3.
- `etl/process_data.py`: Clean data and save it as Parquet.
- `models/model_testing.ipynb`: Train models and compare results against a no-change baseline.
- `dashboard/app.py`: Streamlit dashboard.
- `requirements.txt`: Python dependencies.
- `.gitignore`: Exclude credentials, local data, and generated files.
