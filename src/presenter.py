from src.stats import StatsResult


def _fmt_pct(value: float | None) -> str:
    if value is None:
        return "N/A"
    return f"{value * 100:.2f}%"


def _fmt_float(value: float) -> str:
    return f"{value:.4f}"


def present_no_signals() -> str:
    return "No open gap larger than its own 1-std — not worth too much attention today."


def present_results(results: list[StatsResult]) -> str:
    """Format a list of StatsResults into a readable ranked table."""
    if not results:
        return "No results to display."

    header = f"{'#':<4} {'Ticker':<8} {'Open Gap':>10} {'Mean':>10} {'Std':>10} {'Skew':>10} {'Kurt':>10}"
    separator = "-" * len(header)

    lines = [separator, header, separator]

    for i, r in enumerate(results, start=1):
        row = (
            f"{i:<4} "
            f"{r.ticker:<8} "
            f"{_fmt_pct(r.open_gap):>10} "
            f"{_fmt_pct(r.mean_daily_change):>10} "
            f"{_fmt_pct(r.std_daily_change):>10} "
            f"{_fmt_float(r.skewness):>10} "
            f"{_fmt_float(r.kurtosis):>10}"
        )
        lines.append(row)

    lines.append(separator)
    return "\n".join(lines)
