import yfinance as yf
import pandas as pd


def fetch_price_data(ticker: str, period: str = "6mo") -> pd.DataFrame:
    """Fetch OHLC price data for a single ticker via yfinance."""
    df = yf.download(ticker, period=period, progress=False)
    if df.empty:
        return pd.DataFrame()
    # yfinance may return MultiIndex columns for single ticker; flatten
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df


def fetch_multiple(tickers: list[str], period: str = "6mo") -> dict[str, pd.DataFrame]:
    """Fetch OHLC data for multiple tickers. Skips tickers with no data."""
    result = {}
    for ticker in tickers:
        df = fetch_price_data(ticker, period=period)
        if not df.empty:
            result[ticker] = df
    return result