import pandas as pd


def transform_stock(data):
    # Find the time series key (API returns a 'Meta Data' key plus one time-series key)
    ts_key = None
    for k in data.keys():
        if k.lower() != "meta data":
            ts_key = k
            break

    if ts_key is None:
        raise ValueError("Time series key not found in data")

    df = pd.DataFrame(data[ts_key]).T
    df.index = pd.to_datetime(df.index)

    # Normalize column names like '1. open' -> 'open'
    def _normalize(col):
        if ". " in col:
            return col.split('. ', 1)[1].strip().lower()
        return col.strip().lower()

    df.columns = [_normalize(c) for c in df.columns]

    # Convert values to numeric
    df = df.astype(float)

    df = df.sort_index()
    return df