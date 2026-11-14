from datetime import date
from pathlib import Path
import yfinance as yf

# Download stock data from Yahoo Finance and save it to a CSV file.
def download_stock(symbol):
    symbol = symbol.strip().upper()

    # letters, numbers, dots, and hyphens
    name = symbol.replace(".", "").replace("-", "")
    if not name.isalnum() or len(symbol) > 15:
        raise ValueError(f"Invalid stock symbol: {symbol}")

    # Fetch 10y daily stock data and save to csv
    data = yf.Ticker(symbol).history(period="10y",end=str(date.today()),interval="1d",auto_adjust=False,actions=False,)

    # Handle empty data issues
    if data.empty:
        raise ValueError(f"No data returned for {symbol}")
    folder = Path("data/raw")
    folder.mkdir(parents=True, exist_ok=True)
    output_file = folder / f"{symbol}.csv"
    temporary_file = folder / f"{symbol}.tmp"

    # Replace old csv after new file has been written.
    data.to_csv(temporary_file, index_label="Date")
    temporary_file.replace(output_file)

    print(f"{symbol}: saved {len(data)} rows")

if __name__ == "__main__":
    symbols = Path("stocks.txt").read_text().split()

    if not symbols:
        raise ValueError("Add stock symbols to stocks.txt.")
    for symbol in symbols:
        download_stock(symbol)