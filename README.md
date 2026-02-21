# 商品 ETF 开盘缺口筛选器

**[中文](#商品-etf-开盘缺口筛选器) | [English](#commodity-etf-open-gap-screener)**

---

筛选商品类与股票类 ETF 的早盘开盘缺口，并按历史波动率排名，展示前 5 名及统计分布指标（日均涨跌幅、标准差、偏度、峰度）。

## 快速开始

```bash
uv sync --all-extras
uv run python main.py
uv run pytest tests/ -v
```

## 架构

```
                         main.py
                       （协调层）
                           |
          +--------+-------+-------+---------+
          |        |               |         |
          v        v               v         v
     +---------+  +---------+  +--------+  +-----------+
     | fetcher |  |  price  |  | stats  |  | presenter |
     +---------+  +---------+  +--------+  +-----------+
     | ETF 列表|  | OHLC 数 |  | 开盘   |  | 排名表格  |
     | 来自精选|  | 据 via  |  | 缺口   |  | 输出      |
     | 列表 +  |  | yfinance|  | 均值   |  |           |
     | HTML    |  |         |  | 标准差 |  |           |
     | 解析器  |  |         |  | 偏度   |  |           |
     |         |  |         |  | 峰度   |  |           |
     +---------+  +---------+  +--------+  +-----------+
          |             |           |            |
          v             v           v            v
     [etfdb.com]   [yfinance]   [scipy]     [stdout]
```

### 数据流

```
get_commodity_etfs() -> list[str]
        |
        v
fetch_multiple(tickers) -> dict[str, DataFrame]
        |
        v
compute_stats(ticker, df) -> StatsResult   （每个 ticker）
        |
        v
rank_by_volatility(results, n=5) -> list[StatsResult]
        |
        v
present_results(top) -> str
```

### 核心公式

| 指标 | 公式 | 实现 |
|------|------|------|
| 开盘缺口 | `(今日开盘 - 昨日收盘) / 昨日收盘` | `stats.compute_open_gap()` |
| 日涨跌幅 | `(close_t - close_t-1) / close_t-1` | `pandas.Series.pct_change()` |
| 均值 | 日涨跌幅的算术平均 | `changes.mean()` |
| 标准差（波动率） | 样本标准差 | `changes.std()` (ddof=1) |
| 偏度 | 无偏 Fisher-Pearson | `scipy.stats.skew(bias=False)` |
| 峰度 | 非 Fisher（正态分布 = 3.0） | `scipy.stats.kurtosis(fisher=False)` |

## 自定义

如需筛选不同的 ticker，编辑 `src/fetcher.py` 顶部的 `COMMODITY_ETFS`：

```python
COMMODITY_ETFS = [
    "GLD",   # SPDR Gold Shares
    "SLV",   # iShares Silver Trust
    "USO",   # United States Oil Fund
    # 添加或删除任何 Yahoo Finance 支持的 ticker 符号
]
```

列表接受任何 `yfinance` 识别的 ticker 符号，修改后下次运行即生效，无需改动其他文件。

## 项目结构

```
main.py                          # 协调层，串联所有模块
src/
  fetcher.py                     # 第 1 层：ETF ticker 列表
  price.py                       # 第 2 层：OHLC 价格下载
  stats.py                       # 第 3 层：统计引擎
  presenter.py                   # 第 4 层：表格输出
tests/
  fixtures/commodity_etfs.html   # HTML 测试夹具
  test_fetcher.py                # 7 个测试
  test_price.py                  # 7 个测试
  test_stats.py                  # 30 个测试
  test_presenter.py              # 7 个测试
```

---

# Commodity ETF Open Gap Screener

**[中文](#商品-etf-开盘缺口筛选器) | [English](#commodity-etf-open-gap-screener)**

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
  test_stats.py                  # 30 tests
  test_presenter.py              # 7 tests
```
