"""AWS Glue ETL job: raw stock CSVs in S3 -> one cleaned Parquet dataset in S3.

This is the Spark version of etl/process_data.py and applies the same cleaning rules:
  - lower-case, underscore column names; "Adj Close" becomes adjusted_close
  - symbol comes from the file name (AAPL.csv -> AAPL)
  - date is the first 10 characters of the Date column (the CSVs carry a timezone offset)
  - drop rows with missing values, non-positive prices, or negative / non-integer volume
  - drop duplicate (symbol, date) rows
Output columns: symbol, date, open, high, low, close, adjusted_close, volume.

Run as a Glue job (Spark, Python 3). Paths default to the project buckets and can be overridden with the
job parameters --raw_path and --out_path. The cleaning logic is in clean_prices() so it can be tested
without AWS.
"""
import argparse

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql import functions as F

DEFAULT_RAW_PATH = "s3://cs6705-stocks-873-raw/prices/"
DEFAULT_OUT_PATH = "s3://cs6705-stocks-873-processed/stock_prices/"

PRICE_COLUMNS = ["open", "high", "low", "close", "adjusted_close"]


def clean_prices(raw: DataFrame) -> DataFrame:
    """Clean the raw yfinance CSV rows into the processed schema.

    `raw` is the CSV read with header=True plus a `_source_file` column holding each row's file path.
    """
    df = raw
    for old in df.columns:
        df = df.withColumnRenamed(old, old.strip().lower().replace(" ", "_"))
    df = df.withColumnRenamed("adj_close", "adjusted_close")

    df = (
        df.withColumn("symbol", F.upper(F.regexp_extract(F.col("_source_file"), r"([^/\\]+)\.csv$", 1)))
          .withColumn("date", F.to_date(F.substring(F.col("date").cast("string"), 1, 10), "yyyy-MM-dd"))
    )
    for col in PRICE_COLUMNS + ["volume"]:
        df = df.withColumn(col, F.col(col).cast("double"))

    required = ["symbol", "date"] + PRICE_COLUMNS + ["volume"]
    df = df.dropna(subset=required)

    valid_prices = F.lit(True)
    for col in PRICE_COLUMNS:
        valid_prices = valid_prices & (F.col(col) > 0)
    valid_volume = (F.col("volume") >= 0) & (F.col("volume") % 1 == 0)

    return (
        df.filter(valid_prices & valid_volume)
          .withColumn("volume", F.col("volume").cast("long"))
          .select("symbol", "date", *PRICE_COLUMNS, "volume")
          .dropDuplicates(["symbol", "date"])
          .orderBy("symbol", "date")
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw_path", default=DEFAULT_RAW_PATH)
    parser.add_argument("--out_path", default=DEFAULT_OUT_PATH)
    args, _ = parser.parse_known_args()   # Glue passes extra arguments such as --JOB_NAME

    spark = SparkSession.builder.getOrCreate()

    # input_file_name() works on every Spark version Glue offers (the newer _metadata column does not).
    raw = spark.read.option("header", True).csv(args.raw_path).withColumn("_source_file", F.input_file_name())
    clean = clean_prices(raw)

    n_raw, n_clean = raw.count(), clean.count()
    print(f"Read {n_raw} rows from {args.raw_path}")
    print(f"Kept {n_clean} rows ({n_raw - n_clean} dropped by cleaning)")

    # The data is small, so write a single Parquet file. Re-running the job replaces the old output.
    clean.coalesce(1).write.mode("overwrite").parquet(args.out_path)
    print(f"Wrote Parquet to {args.out_path}")


if __name__ == "__main__":
    main()
