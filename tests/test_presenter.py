from src.presenter import present_results, present_no_signals
from src.stats import StatsResult


def _make_results(n: int = 5) -> list[StatsResult]:
    tickers = ["UNG", "USO", "GLD", "SLV", "DBA"][:n]
    return [
        StatsResult(
            ticker=t,
            open_gap=0.01 * (i + 1),
            mean_daily_change=0.002 * (i + 1),
            std_daily_change=0.03 * (i + 1),
            skewness=0.1 * (i - 2),
            kurtosis=3.0 + 0.5 * i,
            volatility=0.03 * (i + 1),
            price_data=None,
        )
        for i, t in enumerate(tickers)
    ]


class TestPresentResults:
    def test_contains_all_tickers(self):
        results = _make_results()
        output = present_results(results)
        for r in results:
            assert r.ticker in output

    def test_contains_header_columns(self):
        output = present_results(_make_results())
        for header in ("Ticker", "Open Gap", "Mean", "Std", "Skew", "Kurt"):
            assert header in output

    def test_open_gap_formatted_as_percentage(self):
        results = _make_results(1)  # UNG with open_gap=0.01
        output = present_results(results)
        assert "1.00%" in output

    def test_none_open_gap_shows_na(self):
        results = [
            StatsResult("TEST", None, 0.01, 0.02, 0.0, 3.0, 0.02, None)
        ]
        output = present_results(results)
        assert "N/A" in output

    def test_empty_results_no_crash(self):
        output = present_results([])
        assert isinstance(output, str)

    def test_single_result_works(self):
        output = present_results(_make_results(1))
        assert "UNG" in output

    def test_output_has_rank_column(self):
        output = present_results(_make_results())
        assert "#" in output or "Rank" in output


class TestPresentNoSignals:
    def test_returns_string(self):
        assert isinstance(present_no_signals(), str)

    def test_conveys_no_signal(self):
        msg = present_no_signals()
        assert "1-std" in msg or "1std" in msg or "no open gap" in msg.lower()
