from pathlib import Path

from src.fetcher import parse_etf_tickers, get_commodity_etfs

FIXTURES = Path(__file__).parent / "fixtures"


class TestParseEtfTickers:
    def test_extracts_all_tickers_from_html(self):
        html = (FIXTURES / "commodity_etfs.html").read_text()
        tickers = parse_etf_tickers(html)
        assert tickers == ["GLD", "SLV", "USO", "DBA", "UNG"]

    def test_returns_list_of_strings(self):
        html = (FIXTURES / "commodity_etfs.html").read_text()
        tickers = parse_etf_tickers(html)
        assert all(isinstance(t, str) for t in tickers)

    def test_empty_html_returns_empty_list(self):
        tickers = parse_etf_tickers("<html></html>")
        assert tickers == []

    def test_malformed_table_returns_empty_list(self):
        html = "<table><tbody><tr><td>no links here</td></tr></tbody></table>"
        tickers = parse_etf_tickers(html)
        assert tickers == []


class TestGetCommodityEtfs:
    def test_returns_non_empty_list(self):
        tickers = get_commodity_etfs()
        assert len(tickers) > 0

    def test_returns_known_commodity_etfs(self):
        tickers = get_commodity_etfs()
        # Must contain at least some well-known commodity ETFs
        well_known = {"GLD", "SLV", "USO", "DBA", "UNG"}
        assert well_known.issubset(set(tickers))

    def test_all_tickers_are_uppercase_strings(self):
        tickers = get_commodity_etfs()
        for t in tickers:
            assert isinstance(t, str)
            assert t == t.upper()
