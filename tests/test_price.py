from unittest.mock import patch, MagicMock
from datetime import datetime

import pandas as pd
import numpy as np

from src.price import fetch_price_data, fetch_multiple


def _make_ohlc(n_days: int = 10) -> pd.DataFrame:
    """Build a realistic OHLC DataFrame fixture."""
    dates = pd.bdate_range(start=datetime(2025, 6, 1), periods=n_days)
    rng = np.random.default_rng(42)
    close = 100 + rng.standard_normal(n_days).cumsum()
    return pd.DataFrame(
        {
            "Open": close + rng.uniform(-0.5, 0.5, n_days),
            "High": close + rng.uniform(0.5, 1.5, n_days),
            "Low": close - rng.uniform(0.5, 1.5, n_days),
            "Close": close,
            "Volume": rng.integers(1_000_000, 10_000_000, n_days),
        },
        index=dates,
    )


class TestFetchPriceData:
    @patch("src.price.yf.download")
    def test_returns_dataframe_with_ohlc_columns(self, mock_download):
        mock_download.return_value = _make_ohlc()
        df = fetch_price_data("GLD")
        assert isinstance(df, pd.DataFrame)
        for col in ("Open", "High", "Low", "Close"):
            assert col in df.columns

    @patch("src.price.yf.download")
    def test_default_period_is_6mo(self, mock_download):
        mock_download.return_value = _make_ohlc()
        fetch_price_data("GLD")
        _, kwargs = mock_download.call_args
        assert kwargs.get("period") == "6mo"

    @patch("src.price.yf.download")
    def test_custom_period_passed_through(self, mock_download):
        mock_download.return_value = _make_ohlc()
        fetch_price_data("GLD", period="1y")
        _, kwargs = mock_download.call_args
        assert kwargs.get("period") == "1y"

    @patch("src.price.yf.download")
    def test_invalid_ticker_returns_empty_dataframe(self, mock_download):
        mock_download.return_value = pd.DataFrame()
        df = fetch_price_data("FAKETICKER999")
        assert isinstance(df, pd.DataFrame)
        assert df.empty


class TestFetchMultiple:
    @patch("src.price.yf.download")
    def test_returns_dict_of_dataframes(self, mock_download):
        mock_download.return_value = _make_ohlc()
        result = fetch_multiple(["GLD", "SLV"])
        assert isinstance(result, dict)
        assert "GLD" in result
        assert "SLV" in result

    @patch("src.price.yf.download")
    def test_skips_tickers_with_empty_data(self, mock_download):
        def side_effect(*args, **kwargs):
            ticker = args[0] if args else kwargs.get("tickers", "")
            if ticker == "BAD":
                return pd.DataFrame()
            return _make_ohlc()

        mock_download.side_effect = side_effect
        result = fetch_multiple(["GLD", "BAD"])
        assert "GLD" in result
        assert "BAD" not in result

    @patch("src.price.yf.download")
    def test_empty_ticker_list_returns_empty_dict(self, mock_download):
        result = fetch_multiple([])
        assert result == {}
        mock_download.assert_not_called()
