import re
import time

import boto3
import pandas as pd


def prepare_prices(data):
    required = {"symbol", "date", "adjusted_close"}
    if not required.issubset(data.columns):
        raise ValueError("Price data needs symbol, date, and adjusted_close columns.")

    data = data.copy()
    data["date"] = pd.to_datetime(data["date"])
    data["adjusted_close"] = pd.to_numeric(data["adjusted_close"])

    if data.empty or data[list(required)].isna().any().any():
        raise ValueError("Price data is empty or has missing values.")
    if data.duplicated(["symbol", "date"]).any():
        raise ValueError("Duplicate symbol/date rows found. Check the ETL output.")

    return data.sort_values(["symbol", "date"])


def read_athena_prices(database, table, output_location, region="us-west-2"):
    if not all(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) for name in [database, table]):
        raise ValueError("Use letters, numbers, and underscores for database/table names.")
    if not output_location.startswith("s3://"):
        raise ValueError("Query results location must start with s3://.")

    client = boto3.client("athena", region_name=region)
    query = f'SELECT symbol, date, adjusted_close FROM "{table}" ORDER BY symbol, date LIMIT 100001'
    response = client.start_query_execution(QueryString=query, QueryExecutionContext={"Database": database}, ResultConfiguration={"OutputLocation": output_location})
    query_id = response["QueryExecutionId"]
    deadline = time.monotonic() + 60

    while True:
        status = client.get_query_execution(QueryExecutionId=query_id)["QueryExecution"]["Status"]

        if status["State"] == "SUCCEEDED":
            break
        if status["State"] in ["FAILED", "CANCELLED"]:
            raise RuntimeError(status.get("StateChangeReason", status["State"]))
        if time.monotonic() >= deadline:
            client.stop_query_execution(QueryExecutionId=query_id)
            raise TimeoutError("Athena query timed out.")

        time.sleep(0.5)

    rows = []
    for page in client.get_paginator("get_query_results").paginate(QueryExecutionId=query_id):
        rows.extend([[cell.get("VarCharValue") for cell in row["Data"]] for row in page["ResultSet"]["Rows"]])

    if len(rows) > 100001:
        raise ValueError("More than 100,000 prices returned. Narrow the query.")

    return prepare_prices(pd.DataFrame(rows[1:], columns=["symbol", "date", "adjusted_close"]))