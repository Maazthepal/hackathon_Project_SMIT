def load_to_csv(df, filename="stock_data.csv"):
    df.to_csv(filename)
    return filename