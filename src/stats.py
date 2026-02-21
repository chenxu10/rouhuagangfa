from dataclasses import dataclass

import pandas as pd
from scipy import stats as sp_stats


@dataclass
class StatsResult:
    ticker: str
    open_gap: float | None
    mean_daily_change: float
    std_daily_change: float
    skewness: float
    kurtosis: float
    volatility: float
    price_data: pd.DataFrame | None


def compute_daily_changes(df: pd.DataFrame) -> pd.Series:
    """Compute daily percentage changes from Close prices."""
    return df["Close"].pct_change().dropna()


def compute_open_gap(df: pd.DataFrame) -> float | None:
    """Compute the most recent open gap: (today_open - prev_close) / prev_close."""
    if df.empty or len(df) < 2:
        return None
    prev_close = df["Close"].iloc[-2]
    today_open = df["Open"].iloc[-1]
    return (today_open - prev_close) / prev_close


def compute_stats(ticker: str, df: pd.DataFrame) -> StatsResult:
    """Compute all statistical measures for a single ETF."""
    changes = compute_daily_changes(df)
    open_gap = compute_open_gap(df)

    mean_change = float(changes.mean())
    std_change = float(changes.std())
    skewness = float(sp_stats.skew(changes, bias=False)) if len(changes) > 2 else 0.0
    kurtosis = float(sp_stats.kurtosis(changes, bias=False, fisher=False)) if len(changes) > 3 else 0.0

    return StatsResult(
        ticker=ticker,
        open_gap=open_gap,
        mean_daily_change=mean_change,
        std_daily_change=std_change,
        skewness=skewness,
        kurtosis=kurtosis,
        volatility=std_change,
        price_data=None,
    )


def gap_exceeds_n_std(result: StatsResult, n_std: float = 1.0) -> bool:
    """True when today's open gap is larger than n_std standard deviations of the ticker's daily move."""
    if result.open_gap is None:
        return False
    return abs(result.open_gap) > n_std * result.std_daily_change


def rank_by_volatility(results: list[StatsResult], n: int = 5) -> list[StatsResult]:
    """Return top N results sorted by volatility descending."""
    sorted_results = sorted(results, key=lambda r: r.volatility, reverse=True)
    return sorted_results[:n]
