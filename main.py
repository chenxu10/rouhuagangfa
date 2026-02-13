from src.fetcher import get_commodity_etfs
from src.price import fetch_multiple
from src.stats import compute_stats, rank_by_volatility
from src.presenter import present_results

TOP_N = 5


def main():
    print("Commodity ETF Open Gap Screener")
    print("=" * 40)

    print("\n[1/4] Fetching commodity ETF list...")
    tickers = get_commodity_etfs()
    print(f"      Found {len(tickers)} commodity ETFs")

    print("\n[2/4] Downloading price data (6mo)...")
    price_data = fetch_multiple(tickers)
    print(f"      Got data for {len(price_data)}/{len(tickers)} tickers")

    print("\n[3/4] Computing statistics...")
    all_stats = []
    for ticker, df in price_data.items():
        stats = compute_stats(ticker, df)
        all_stats.append(stats)

    top = rank_by_volatility(all_stats, n=TOP_N)
    print(f"      Ranked {len(all_stats)} ETFs, selected top {len(top)}")

    print(f"\n[4/4] Top {TOP_N} Commodity ETFs by Volatility\n")
    print(present_results(top))


if __name__ == "__main__":
    main()
