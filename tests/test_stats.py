import pandas as pd
import numpy as np
import pytest

from src.stats import (
    compute_daily_changes,
    compute_open_gap,
    compute_stats,
    rank_by_volatility,
    gap_exceeds_n_std,
    StatsResult,
)


def _make_df(opens: list, closes: list) -> pd.DataFrame:
    """Minimal OHLC fixture from known open/close sequences."""
    n = len(closes)
    dates = pd.bdate_range(start="2025-06-01", periods=n)
    return pd.DataFrame(
        {
            "Open": opens,
            "High": [c + 1 for c in closes],
            "Low": [c - 1 for c in closes],
            "Close": closes,
        },
        index=dates,
    )


# --- compute_daily_changes ---

class TestComputeDailyChanges:
    def test_pct_change_on_known_data(self):
        df = _make_df(
            opens=[100, 102, 101],
            closes=[100, 102, 101],
        )
        changes = compute_daily_changes(df)
        # (102-100)/100 = 0.02, (101-102)/102 = -0.0098...
        assert len(changes) == 2
        assert abs(changes.iloc[0] - 0.02) < 1e-9
        assert abs(changes.iloc[1] - (-1 / 102)) < 1e-9

    def test_returns_series(self):
        df = _make_df([100, 105], [100, 105])
        changes = compute_daily_changes(df)
        assert isinstance(changes, pd.Series)

    def test_single_row_returns_empty(self):
        df = _make_df([100], [100])
        changes = compute_daily_changes(df)
        assert len(changes) == 0


# --- compute_open_gap ---

class TestComputeOpenGap:
    def test_positive_gap(self):
        # prev close=100, today open=105 → gap = 5%
        df = _make_df(opens=[100, 105], closes=[100, 110])
        gap = compute_open_gap(df)
        assert abs(gap - 0.05) < 1e-9

    def test_negative_gap(self):
        # prev close=100, today open=95 → gap = -5%
        df = _make_df(opens=[100, 95], closes=[100, 90])
        gap = compute_open_gap(df)
        assert abs(gap - (-0.05)) < 1e-9

    def test_zero_gap(self):
        df = _make_df(opens=[100, 100], closes=[100, 102])
        gap = compute_open_gap(df)
        assert abs(gap) < 1e-9

    def test_single_row_returns_none(self):
        df = _make_df([100], [100])
        gap = compute_open_gap(df)
        assert gap is None

    def test_empty_df_returns_none(self):
        df = pd.DataFrame()
        gap = compute_open_gap(df)
        assert gap is None


# --- compute_stats ---

class TestComputeStats:
    def _symmetric_df(self):
        """Close prices that produce perfectly symmetric daily changes."""
        # Use additive changes for true symmetry: +2, -2, +2, -2, ...
        closes = [100.0, 102.0, 100.0, 102.0, 100.0, 102.0,
                  100.0, 102.0, 100.0, 102.0, 100.0]
        opens = closes.copy()
        return _make_df(opens, closes)

    def test_returns_stats_result(self):
        df = self._symmetric_df()
        result = compute_stats("TEST", df)
        assert isinstance(result, StatsResult)

    def test_ticker_preserved(self):
        df = self._symmetric_df()
        result = compute_stats("GLD", df)
        assert result.ticker == "GLD"

    def test_mean_daily_change_near_zero_for_symmetric(self):
        df = self._symmetric_df()
        result = compute_stats("TEST", df)
        assert abs(result.mean_daily_change) < 0.005

    def test_std_daily_change_positive(self):
        df = self._symmetric_df()
        result = compute_stats("TEST", df)
        assert result.std_daily_change > 0

    def test_std_daily_change_known_value(self):
        # Constant 1% daily change → std = 0
        closes = [100, 101, 102.01, 103.0301]
        opens = closes.copy()
        df = _make_df(opens, closes)
        result = compute_stats("TEST", df)
        assert result.std_daily_change < 0.0001

    def test_skewness_near_zero_for_symmetric(self):
        df = self._symmetric_df()
        result = compute_stats("TEST", df)
        assert abs(result.skewness) < 0.3

    def test_kurtosis_is_float(self):
        df = self._symmetric_df()
        result = compute_stats("TEST", df)
        assert isinstance(result.kurtosis, float)

    def test_open_gap_included(self):
        df = _make_df(
            opens=[100, 105, 103],
            closes=[100, 110, 108],
        )
        result = compute_stats("TEST", df)
        # last open gap: (103 - 110) / 110
        expected = (103 - 110) / 110
        assert abs(result.open_gap - expected) < 1e-9

    def test_volatility_equals_std(self):
        df = self._symmetric_df()
        result = compute_stats("TEST", df)
        assert abs(result.volatility - result.std_daily_change) < 1e-9


# --- rank_by_volatility ---

class TestRankByVolatility:
    def _make_results(self):
        return [
            StatsResult("A", 0.01, 0.05, 0.10, 0.0, 3.0, 0.10, None),
            StatsResult("B", 0.02, 0.15, 0.30, 0.1, 3.5, 0.30, None),
            StatsResult("C", 0.03, 0.10, 0.20, -0.1, 2.5, 0.20, None),
        ]

    def test_returns_top_n(self):
        results = self._make_results()
        top = rank_by_volatility(results, n=2)
        assert len(top) == 2

    def test_sorted_descending_by_volatility(self):
        results = self._make_results()
        top = rank_by_volatility(results, n=3)
        assert top[0].ticker == "B"
        assert top[1].ticker == "C"
        assert top[2].ticker == "A"

    def test_n_larger_than_list(self):
        results = self._make_results()
        top = rank_by_volatility(results, n=10)
        assert len(top) == 3

    def test_empty_list(self):
        top = rank_by_volatility([], n=5)
        assert top == []


# --- gap_exceeds_n_std ---

class TestGapExceedsNStd:
    def _result(self, open_gap, std):
        return StatsResult("T", open_gap, 0.0, std, 0.0, 3.0, std, None)

    def test_none_gap_returns_false(self):
        assert gap_exceeds_n_std(self._result(None, 0.02)) is False

    def test_gap_below_std_returns_false(self):
        assert gap_exceeds_n_std(self._result(0.01, 0.02)) is False

    def test_gap_equal_to_std_returns_false(self):
        assert gap_exceeds_n_std(self._result(0.02, 0.02)) is False

    def test_gap_above_std_returns_true(self):
        assert gap_exceeds_n_std(self._result(0.03, 0.02)) is True

    def test_negative_gap_above_std_in_abs_returns_true(self):
        assert gap_exceeds_n_std(self._result(-0.03, 0.02)) is True

    def test_two_std_threshold_not_exceeded(self):
        # gap=0.03, std=0.02 → 2*std=0.04, gap < threshold → False
        assert gap_exceeds_n_std(self._result(0.03, 0.02), n_std=2.0) is False

    def test_two_std_threshold_exceeded(self):
        # gap=0.05, std=0.02 → 2*std=0.04, gap > threshold → True
        assert gap_exceeds_n_std(self._result(0.05, 0.02), n_std=2.0) is True

    def test_three_std_threshold_exceeded(self):
        # gap=0.07, std=0.02 → 3*std=0.06, gap > threshold → True
        assert gap_exceeds_n_std(self._result(0.07, 0.02), n_std=3.0) is True

    def test_default_n_std_is_one(self):
        # Explicit n_std=1.0 should match default behaviour
        r = self._result(0.03, 0.02)
        assert gap_exceeds_n_std(r) == gap_exceeds_n_std(r, n_std=1.0)
