# Commodity ETF Open Gap Screener

Screens commodity ETFs for morning open gaps and ranks them by historical volatility. Presents the top 5 with statistical distribution metrics (mean daily change, standard deviation, skewness, kurtosis).

## Quick Start

```bash
uv sync --all-extras
uv run python main.py
uv run pytest tests/ -v
```

## Architecture

```
                         main.py
                     (orchestrator)
                           |
          +--------+-------+-------+---------+
          |        |               |         |
          v        v               v         v
     +---------+  +---------+  +--------+  +-----------+
     | fetcher |  |  price  |  | stats  |  | presenter |
     +---------+  +---------+  +--------+  +-----------+
     | ETF list|  | OHLC via|  | open   |  | ranked    |
     | from    |  | yfinance|  | gap    |  | table     |
     | curated |  |         |  | mean   |  | output    |
     | list +  |  |         |  | std    |  |           |
     | HTML    |  |         |  | skew   |  |           |
     | parser  |  |         |  | kurt   |  |           |
     +---------+  +---------+  +--------+  +-----------+
          |             |           |            |
          v             v           v            v
     [etfdb.com]   [yfinance]   [scipy]     [stdout]
```

### Data Flow

```
get_commodity_etfs() -> list[str]
        |
        v
fetch_multiple(tickers) -> dict[str, DataFrame]
        |
        v
compute_stats(ticker, df) -> StatsResult   (per ticker)
        |
        v
rank_by_volatility(results, n=5) -> list[StatsResult]
        |
        v
present_results(top) -> str
```

### Key Formulas

| Metric | Formula | Implementation |
|--------|---------|----------------|
| Open Gap | `(today_open - prev_close) / prev_close` | `stats.compute_open_gap()` |
| Daily Change | `(close_t - close_t-1) / close_t-1` | `pandas.Series.pct_change()` |
| Mean | arithmetic mean of daily changes | `changes.mean()` |
| Std (volatility) | sample standard deviation | `changes.std()` (ddof=1) |
| Skewness | unbiased Fisher-Pearson | `scipy.stats.skew(bias=False)` |
| Kurtosis | non-Fisher (normal = 3.0) | `scipy.stats.kurtosis(fisher=False)` |

## Customisation

To screen a different set of tickers, edit `COMMODITY_ETFS` at the top of `src/fetcher.py`:

```python
COMMODITY_ETFS = [
    "GLD",   # SPDR Gold Shares
    "SLV",   # iShares Silver Trust
    "USO",   # United States Oil Fund
    # add or remove any Yahoo Finance-valid ticker symbol
]
```

The list accepts any ticker symbol recognised by `yfinance`. Changes take effect immediately on the next run — no other files need to be modified.

## Project Structure

```
main.py                          # Orchestrator, wires all layers
src/
  fetcher.py                     # Layer 1: ETF ticker list
  price.py                       # Layer 2: OHLC price download
  stats.py                       # Layer 3: Statistical engine
  presenter.py                   # Layer 4: Table output
tests/
  fixtures/commodity_etfs.html   # HTML fixture for parser tests
  test_fetcher.py                # 7 tests
  test_price.py                  # 7 tests
  test_stats.py                  # 21 tests
  test_presenter.py              # 7 tests
```
