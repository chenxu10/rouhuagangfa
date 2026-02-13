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

## Maintenance Notes

### Things That Will Break

1. **yfinance is unofficial.** Yahoo Finance can change their API without notice. When `fetch_price_data()` starts returning empty DataFrames for valid tickers, yfinance likely needs an upgrade or replacement. Pin the version in production.

2. **Delisted ETFs.** The curated list in `fetcher.py` will go stale. JJC is already delisted. Review `COMMODITY_ETFS` quarterly. The code handles delisted tickers gracefully (skips them), but a shrinking list degrades coverage.

3. **etfdb.com scraper is dormant.** `parse_etf_tickers()` is tested and ready but unused in production because etfdb.com is behind Cloudflare. If you solve the Cloudflare challenge (Selenium, paid proxy, API key), wire it into `get_commodity_etfs()` to replace the hardcoded list.

4. **Kurtosis convention.** We use non-Fisher kurtosis (normal = 3.0). Some teams expect excess kurtosis (normal = 0.0). Check `fisher=False` in `stats.py` if values look off by 3.

### Reliability Concerns

1. **No retry logic.** `fetch_price_data()` makes a single attempt per ticker. Network flakes will silently drop tickers. For production, add retries with exponential backoff or use `tenacity`.

2. **Sequential downloads.** `fetch_multiple()` downloads one ticker at a time. 22 tickers at ~1s each = ~22s. This is fine for a POC but won't scale. See scaling section below.

3. **No caching.** Every run re-downloads 6 months of data. For repeated runs within the same trading day, cache to disk (e.g., `diskcache` or a simple pickle with TTL).

4. **Market hours awareness.** The open gap is only meaningful when computed after market open. Running this at 3 AM will show yesterday's gap. Consider adding a market-hours check or timestamp to the output.

### Scaling Path

| Bottleneck | Current | Fix |
|------------|---------|-----|
| Download speed | Sequential, ~22s | Use `asyncio` + `aiohttp` or `concurrent.futures.ThreadPoolExecutor` |
| Ticker count | 22 hardcoded | Scrape etfdb.com or use a proper ETF database API |
| Data freshness | Re-download every run | Add disk cache with intraday TTL |
| Output format | stdout only | Add JSON output, Slack webhook, or email |
| Scheduling | Manual `python main.py` | `cron` job at market open (9:31 AM ET) or `APScheduler` |
| Observability | Print statements | Swap `print()` for `logging` module with levels |

### Test Philosophy

All 42 tests are **fast, isolated, and deterministic**:
- Network calls are mocked (`unittest.mock.patch`)
- Statistical tests use hand-calculable fixtures with known outputs
- HTML parsing tests use a local fixture file
- No test depends on another test's state

To run: `uv run pytest tests/ -v`
