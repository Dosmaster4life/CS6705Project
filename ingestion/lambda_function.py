import json
import os
import time
from datetime import datetime, timezone
import boto3
import yfinance as yf

# Lambda's home directory is read-only; redirect yfinance cache to /tmp
yf.set_tz_cache_location("/tmp/py-yfinance")

s3 = boto3.client("s3")


def get_config() -> tuple[str, str, list[str]]:
    bucket_name = os.environ["BUCKET_NAME"].strip()
    s3_prefix = os.environ["S3_PREFIX"].strip().strip("/")
    raw_symbols = os.environ["SYMBOLS"]

    if not bucket_name:
        raise ValueError("BUCKET_NAME cannot be empty.")
    if not s3_prefix:
        raise ValueError("S3_PREFIX cannot be empty.")

    symbols = [s.strip().upper() for s in raw_symbols.split(",") if s.strip()]
    if not symbols:
        raise ValueError("SYMBOLS must contain at least one ticker.")

    return bucket_name, s3_prefix, symbols


def download_and_upload_stock(symbol: str, bucket_name: str, s3_prefix: str) -> int:
    # Letters, numbers, dots, and hyphens
    name = symbol.replace(".", "").replace("-", "")
    if not name.isalnum() or len(symbol) > 15:
        raise ValueError(f"Invalid stock symbol: {symbol}")

    # Fetch 10y daily stock data through the latest completed session
    data = yf.Ticker(symbol).history(
        period="10y",
        interval="1d",
        auto_adjust=False,
        actions=False,
    )

    if data.empty:
        raise ValueError(f"No data returned for {symbol}")

    # Serialize directly to an in-memory CSV string and upload to S3
    csv_buffer = data.to_csv(index_label="Date")
    s3_key = f"{s3_prefix}/{symbol}.csv"

    s3.put_object(
        Bucket=bucket_name,
        Key=s3_key,
        Body=csv_buffer.encode("utf-8"),
        ContentType="text/csv",
    )

    print(f"{symbol}: uploaded {len(data)} rows to s3://{bucket_name}/{s3_key}")
    return len(data)


def lambda_handler(event, context):
    bucket_name, s3_prefix, symbols = get_config()
    succeeded, failed = [], {}

    for symbol in symbols:
        try:
            download_and_upload_stock(symbol, bucket_name, s3_prefix)
            succeeded.append(symbol)
            time.sleep(0.5)  # Gentle pacing to avoid Yahoo Finance rate limits
        except Exception as exc:
            print(f"{symbol}: failed - {exc}")
            failed[symbol] = str(exc)

    if succeeded:
        manifest = {
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "succeeded": succeeded,
            "failed": failed,
        }
        s3.put_object(
            Bucket=bucket_name,
            Key="triggers/success.json",
            Body=json.dumps(manifest, indent=2).encode("utf-8"),
            ContentType="application/json",
        )
        print(f"Uploaded sentinel file to s3://{bucket_name}/triggers/success.json")

    return {
        "statusCode": 200 if not failed else 207,
        "succeeded": succeeded,
        "failed": failed,
    }