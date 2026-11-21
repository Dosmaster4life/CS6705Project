from pathlib import Path

import pandas as pd
import streamlit as st

from data_sources import prepare_prices, read_athena_prices

ROOT = Path(__file__).resolve().parents[1]


@st.cache_data(ttl=300)
def load_athena(database, table, output):
    return read_athena_prices(database, table, output)


st.set_page_config(page_title="Stock Data Pipeline", layout="wide")
st.title("Stock Data Pipeline")
st.caption("CS 6705 | Jeffery Hatch, Skyler Turner, Fred Walter")

source = st.sidebar.selectbox("Price data", ["Local Parquet", "Athena"])

try:
    if source == "Local Parquet":
        prices = prepare_prices(pd.read_parquet(ROOT / "data/processed/stock_prices.parquet"))
    else:
        database = st.sidebar.text_input("Database", "cs6705_stocks")
        table = st.sidebar.text_input("Table", "stock_prices")
        output = st.sidebar.text_input("Query results location", "s3://cs6705-stocks-873-processed/athena-results/")

        if st.sidebar.button("Refresh prices"):
            load_athena.clear()

        prices = load_athena(database, table, output)
except Exception as error:
    st.error(f"Could not load prices: {error}")
    st.stop()

symbol = st.sidebar.selectbox("Stock", sorted(prices["symbol"].unique()))
folder = ROOT / "data/model_output"
files = sorted(folder.glob("predictions_test_vol_5d_*.parquet"), key=lambda path: path.stat().st_mtime, reverse=True)

history, predictions, forecasts, results = st.tabs(["Prices", "Test predictions", "Latest forecasts", "Model results"])

with history:
    stock = prices[prices["symbol"] == symbol].sort_values("date")
    st.subheader(f"{symbol} adjusted close")
    st.line_chart(stock.set_index("date")[["adjusted_close"]])
    st.caption(f"Data through {stock['date'].max().date()}")

if files:
    selected = st.sidebar.selectbox("Model run", files, format_func=lambda path: path.stem.removeprefix("predictions_test_"))
    tag = selected.stem.removeprefix("predictions_test_")

    try:
        frame = pd.read_parquet(selected)
        frame["date"] = pd.to_datetime(frame["date"])
        frame = frame[frame["symbol"] == symbol].sort_values("date")
        models = [name for name in frame.select_dtypes(include="number").columns if name != "target"]

        with predictions:
            st.subheader(f"{symbol}: next 5-day volatility")
            chosen = st.multiselect("Models", models, default=["GRU"] if "GRU" in models else models[:1])
            st.line_chart(frame.set_index("date")[["target"] + chosen] * 100, y_label="Daily return volatility (%)")

            errors = frame[models].sub(frame["target"], axis=0)
            scores = pd.DataFrame({"MAE": errors.abs().mean() * 100, "RMSE": errors.pow(2).mean().pow(0.5) * 100})

            st.dataframe(scores.rename_axis("model").reset_index(), hide_index=True)
            st.caption("Date is the forecast date, after market close. The target is the standard deviation of the next 5 trading-day returns, not a price-change forecast. Errors are in percentage points.")

        with forecasts:
            path = folder / f"forecasts_latest_{tag}.parquet"

            if path.exists():
                latest = pd.read_parquet(path).rename(columns={"date": "as_of", "GRU": "volatility_percent"})
                latest["volatility_percent"] *= 100

                st.dataframe(latest[["symbol", "as_of", "volatility_percent"]], hide_index=True)
                st.caption("Forecasts use each stock's latest saved data date. Volatility is not annualized and does not predict direction.")

                if (latest["volatility_percent"] < 0).any():
                    st.warning("The model produced negative volatility. Review it before using these forecasts.")
            else:
                st.info("Run the updated notebook to save latest forecasts.")

        with results:
            path = folder / f"results_{tag}.csv"

            if path.exists():
                scores = pd.read_csv(path)
                st.dataframe(scores[["model", "val_MAE", "test_MAE", "test_RMSE", "train_sec"]], hide_index=True)
                st.caption("MAE/RMSE here use decimal-return units. Results are exploratory; several targets were examined. Training time includes tuning where used.")
            else:
                st.info("No results CSV found for this run.")

    except Exception as error:
        st.error(f"Could not load model results: {error}")
else:
    st.info("Run the vol_5d notebook to generate model outputs.")