from api_client.client import fetch_api


def extract_stock(symbol, interval="1min", API_KEY=None):
    """Fetch intraday time series for `symbol` at `interval`.

    Returns: (data, cached) where `cached` is True when data came from cache/sample.
    """
    # Correct Alpha Vantage base URL
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "TIME_SERIES_INTRADAY",
        "symbol": symbol.upper(),
        "interval": interval,
    }

    # Include apikey if provided (some callers supply via secrets or input)
    if API_KEY:
        params["apikey"] = API_KEY

    data, cached = fetch_api(url, params)
    return data, cached