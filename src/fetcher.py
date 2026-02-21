from bs4 import BeautifulSoup

COMMODITY_ETFS = [
    "GLD", "IAU", "SLV", "USO", "BNO", "UNG", "UGA",
    "DBA", "DBC", "GSG", "PDBC", "COMT", "SPY",
    "CPER", "WEAT", "CORN", "SOYB",
    "GDX", "GDXJ", "SIL", "CQQQ", "QQQ","BRK-B","PDD"
]


def parse_etf_tickers(html: str) -> list[str]:
    """Extract ETF ticker symbols from an etfdb.com HTML table."""
    soup = BeautifulSoup(html, "html.parser")
    tickers = []
    for row in soup.select("table tbody tr"):
        link = row.select_one("td a")
        if link and link.text.strip():
            tickers.append(link.text.strip().upper())
    return tickers


def get_commodity_etfs() -> list[str]:
    """Return a list of commodity ETF tickers.

    Uses a curated fallback list since etfdb.com is behind Cloudflare.
    The parse_etf_tickers function is ready for when live HTML is available.
    """
    return list(COMMODITY_ETFS)
