from pathlib import Path
import pandas as pd

# Just using these 5 columns for the MVP, we can add more features later through other libraries or sources
PRICE_COLUMNS = ["open", "high", "low", "close", "adjusted_close"]

def clean_stock(file):
    data = pd.read_csv(file)
    original_rows = len(data)

    data.columns = data.columns.str.lower().str.replace(" ", "_")
    data = data.rename(columns={"adj_close": "adjusted_close"})

    keep_cols = ["date"] + PRICE_COLUMNS + ["volume"]
    data = data[keep_cols].copy()
    data["symbol"] = file.stem

    data["date"] = pd.to_datetime(
        data["date"].astype(str).str[:10],
        format="%Y-%m-%d",
        errors="coerce",
    ).dt.date

    for col in PRICE_COLUMNS + ["volume"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    data = data.dropna(subset=keep_cols)

    # Prices need to be positive, volume must be a non negative integer
    valid_prices = (data[PRICE_COLUMNS] > 0).all(axis=1)
    valid_volume = (data["volume"] >= 0) & (data["volume"] % 1 == 0)

    data = data[valid_prices & valid_volume].drop_duplicates(subset=["date"], keep="last").copy()
    if data.empty:
        raise ValueError(f"No valid data in {file.name}")

    data[PRICE_COLUMNS] = data[PRICE_COLUMNS].astype("float64")
    data["volume"] = data["volume"].astype("int64")

    print(f"{file.stem}: kept {len(data)} of {original_rows} rows")
    return data[["symbol"] + keep_cols]

def main():
    files = sorted(Path("data/raw").glob("*.csv"))
    if not files:
        raise FileNotFoundError("No CSV files found in data/raw.")

    stocks = [clean_stock(f) for f in files]
    data = pd.concat(stocks, ignore_index=True).sort_values(["symbol", "date"])

    folder = Path("data/processed")
    folder.mkdir(parents=True, exist_ok=True)
    output_file = folder / "stock_prices.parquet"
    data.to_parquet(output_file, index=False)

    print(f"Saved {len(data)} rows to {output_file}")

if __name__ == "__main__":
    main()